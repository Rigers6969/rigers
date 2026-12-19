"""Content Studio - one dashboard with two tabs: a psychology voiceover
generator and a shot-list media finder.

    streamlit run studio.py --server.port 8505

Both tools' logic lives directly in this file (voiceover script writing +
text-to-speech) plus the shotsource/ package (media finder). No other
files in this repo are required - see shotsource/ for its own sources,
quality filter, and caching.
"""
from __future__ import annotations

import env_config  # noqa: F401  (loads .env before any os.environ.get default below)

import asyncio
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

import streamlit as st

APP_DIR = Path(__file__).resolve().parent
VOICEOVER_OUTPUT_DIR = APP_DIR / "voiceover_output"

DEFAULT_TARGET_WORDS = 10_000
MIN_TARGET_WORDS = 500
MAX_TARGET_WORDS = 20_000
WORDS_PER_SECTION = 900
MAX_SECTIONS = 40
TTS_MAX_CHARS = 3000

# British male neural voices offered by Microsoft Edge's TTS service.
UK_MALE_VOICES = {
    "Ryan (British, male)": "en-GB-RyanNeural",
    "Thomas (British, male)": "en-GB-ThomasNeural",
}

ProgressCB = Callable[[str], None]


class ScriptGenerationError(RuntimeError):
    pass


class VoiceSynthesisError(RuntimeError):
    pass


@dataclass
class VoiceoverResult:
    script: str
    word_count: int
    audio_path: Path


def _word_count(text: str) -> int:
    return len(text.split())


# --------------------------------------------------------------------------
# Script writing - subclasses implement _call_model only. A 10,000-word
# script is far beyond any single LLM call's reliable output length, so
# the script is planned as an outline and then written section by
# section, each one continuing from the tail of the last, until the
# target word count is reached.
# --------------------------------------------------------------------------

OUTLINE_PROMPT_TEMPLATE = """You are a psychology educator planning a long-form spoken-word script for a voiceover video.

Topic: "{topic}"

Produce a numbered outline of exactly {num_sections} sections that together give a thorough, well-organized tour of this topic for a general audience - covering distinct sub-themes, concepts, or angles with a logical progression (no repetition between sections).

Respond with ONLY the outline, one short section title per line, formatted as "1. Title", "2. Title", etc. No other prose.
"""

SECTION_PROMPT_TEMPLATE = """You are writing section {index} of {total} of a long-form spoken-word script about psychology.

Topic: "{topic}"

Full outline:
{outline}

This section's focus: "{section_title}"

Previously written script (tail end, for continuity - do not repeat or summarize it, just continue naturally from it):
{tail}

Write this section as natural spoken narration for a voiceover: plain prose only, no headings, no stage directions, no markdown, no bullet points. Use a warm, clear, explanatory tone aimed at a general audience. Aim for about {words_per_section} words. Continue directly from where the previous section left off - do not reintroduce the overall topic or greet the listener again unless this is section 1.
"""


def _with_guide(prompt: str, guide: str) -> str:
    """Puts the channel playbook on top of a prompt; its rules win over the default psychology framing."""
    prompt = prompt.replace("a psychology educator", "a documentary scriptwriter").replace("about psychology", "")
    return (f"{guide}\n\nThe playbook above decides the structure, tone and rules; where the task below "
            f"says otherwise, follow the playbook.\n\n{prompt}")


class BaseScriptWriter:
    def _call_model(self, prompt: str, max_tokens: int) -> str:
        raise NotImplementedError

    def generate_outline(self, topic: str, num_sections: int, guide: str = "") -> list[str]:
        prompt = OUTLINE_PROMPT_TEMPLATE.format(topic=topic, num_sections=num_sections)
        if guide:
            prompt = _with_guide(prompt, guide)
        raw = self._call_model(prompt, max_tokens=1024)
        lines = [re.sub(r"^\s*\d+[\.\)]\s*", "", line).strip() for line in raw.splitlines()]
        lines = [line for line in lines if line]
        if not lines:
            raise ScriptGenerationError("Model returned no outline sections")
        return lines[:num_sections]

    def generate_script(
        self, topic: str, target_words: int = DEFAULT_TARGET_WORDS, progress: Optional[ProgressCB] = None,
        guide: str = "",
    ) -> str:
        """Writes a spoken-word script of roughly `target_words` words on
        `topic`, section by section, and returns the joined text.

        guide: the channel's playbook (playbook.guide()) - its structure,
        rules, tone and learned lessons replace the default psychology
        framing in every prompt."""
        if not topic.strip():
            raise ValueError("topic must not be empty")
        if target_words <= 0:
            raise ValueError("target_words must be positive")

        num_sections = max(1, min(MAX_SECTIONS, round(target_words / WORDS_PER_SECTION)))
        # The section COUNT is planned against the fixed WORDS_PER_SECTION
        # chunking size, but each section's own word-count INSTRUCTION must
        # scale to the real target - a short 90-word target still plans to
        # exactly 1 section, but telling the model to "aim for about 900
        # words" for it (the old behavior) overshoots by 10x. This was
        # invisible on the original 10,000-word default (900 vs. ~909 is a
        # rounding error) but broke badly on a short target.
        words_per_section = max(40, round(target_words / num_sections))
        if progress:
            progress(f"Planning {num_sections} sections...")
        outline = self.generate_outline(topic, num_sections, guide)
        outline_text = "\n".join(f"{i + 1}. {title}" for i, title in enumerate(outline))

        sections: list[str] = []
        total_words = 0
        section_titles = list(outline)
        index = 0
        # Walk the outline first; if it runs out before the target word count
        # is hit, keep asking for further related sections rather than
        # stopping short - the outline is a plan, not a hard cap.
        while total_words < target_words and index < MAX_SECTIONS * 2:
            index += 1
            if index <= len(section_titles):
                section_title = section_titles[index - 1]
            else:
                section_title = f"A further, related psychological insight about {topic} not yet covered"

            tail = " ".join(sections[-1].split()[-120:]) if sections else "(this is the start of the script)"
            prompt = SECTION_PROMPT_TEMPLATE.format(
                index=index,
                total=max(index, len(section_titles)),
                topic=topic,
                outline=outline_text,
                section_title=section_title,
                tail=tail,
                words_per_section=words_per_section,
            )
            if guide:
                prompt = _with_guide(prompt, guide)
            if progress:
                progress(f"Writing section {index} ({total_words}/{target_words} words so far)...")
            text = self._call_model(prompt, max_tokens=2048).strip()
            if not text:
                raise ScriptGenerationError(f"Model returned an empty section {index}")
            sections.append(text)
            total_words += _word_count(text)

        return "\n\n".join(sections)


class OllamaScriptWriter(BaseScriptWriter):
    def __init__(self, model: str = "llama3", host: str = "http://localhost:11434", request_timeout: float = 600):
        self.model = model
        self.host = host.rstrip("/")
        self.request_timeout = request_timeout

    def _installed_model(self) -> str:
        """The chosen model if Ollama has it, else one it does have (llama first) - instead of failing."""
        import re
        import requests

        try:
            names = [m.get("name", "") for m in requests.get(f"{self.host}/api/tags", timeout=5).json().get("models", [])]
        except Exception as exc:
            raise RuntimeError(f"Ollama isn't running at {self.host} - start it with start.bat (or run: ollama serve)") from exc
        if self.model in names or any(n.split(":")[0] == self.model for n in names):
            return self.model
        chat = [n for n in names if not re.search(r"embed|vision|whisper", n, re.I)]
        if not chat:
            raise RuntimeError("Ollama has no AI model yet - start the app with start.bat (it downloads one), or run: ollama pull llama3.2")
        return next((n for pref in ("llama3.2", "llama3.1", "llama3", "qwen", "gemma", "mistral", "phi")
                     for n in chat if n.startswith(pref)), chat[0])

    def _call_model(self, prompt: str, max_tokens: int) -> str:
        import requests

        if not getattr(self, "_checked", False):
            self.model, self._checked = self._installed_model(), True
        resp = requests.post(
            f"{self.host}/api/generate",
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.7, "num_predict": max_tokens},
            },
            timeout=self.request_timeout,
        )
        resp.raise_for_status()
        return resp.json().get("response", "")


DEFAULT_CLAUDE_MODEL = "claude-sonnet-5-5"  # the current Sonnet: same price as claude-sonnet-5, better writing

# Claude 5 models think before they answer, and that thinking counts towards max_tokens - so they get room
# for it on top of the words asked for, and medium effort (enough for scripts, and it keeps the bill small).
_THINKING_MODELS = ("claude-sonnet-5", "claude-opus-5", "claude-haiku-5", "claude-fable-5", "claude-mythos-5")
# models that take server-side fallbacks: if Claude declines a topic, a fallback model answers in the same call
_FALLBACK_MODELS = ("claude-sonnet-5-5", "claude-opus-5-5", "claude-opus-5", "claude-fable-5-1", "claude-fable-5-2")
THINKING_ROOM = 6000


class ClaudeScriptWriter(BaseScriptWriter):
    def __init__(self, api_key: str, model: str = DEFAULT_CLAUDE_MODEL):
        import anthropic

        self.client = anthropic.Anthropic(api_key=api_key)
        # the model box is shared with Ollama: a name like "llama3" left in it means "the default" here
        self.model = model if str(model or "").startswith("claude-") else DEFAULT_CLAUDE_MODEL

    def _requests(self, prompt: str, max_tokens: int) -> list[tuple[str, dict]]:
        """The request, best first; the later ones only drop what an older SDK or model doesn't take."""
        thinks = self.model.startswith(_THINKING_MODELS)
        base = {"model": self.model, "max_tokens": min(16000, max_tokens + THINKING_ROOM) if thinks else max_tokens,
                "messages": [{"role": "user", "content": prompt}]}
        tries = []
        if thinks:
            tuned = {**base, "output_config": {"effort": "medium"}}
            if self.model in _FALLBACK_MODELS:
                tries.append(("beta", {**tuned, "betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"}))
            tries.append(("std", tuned))
        tries.append(("std", base))
        return tries

    def _call_model(self, prompt: str, max_tokens: int) -> str:
        import anthropic

        response, last = None, None
        for kind, req in self._requests(prompt, max_tokens):
            try:
                api = self.client.beta.messages if kind == "beta" else self.client.messages
                response = api.create(**req)
                break
            except (TypeError, AttributeError, anthropic.BadRequestError) as exc:  # older SDK, or a field not taken
                last = exc
        if response is None:
            raise last
        import claude_usage  # this month's Claude cost, shown on the Autopilot page

        claude_usage.record(getattr(response, "model", None) or self.model, getattr(response, "usage", None) or {})
        if response.stop_reason == "refusal":
            details = getattr(response, "stop_details", None)
            why = getattr(details, "category", None) or "no reason given"
            raise RuntimeError(f"Claude declined to write this ({why}) - try a different topic.")
        text = "".join(b.text for b in response.content if getattr(b, "type", "") == "text").strip()
        if not text:
            raise RuntimeError(f"Claude sent back no text (stopped: {response.stop_reason}) - try again.")
        return text


# --------------------------------------------------------------------------
# Text-to-speech - Microsoft Edge's free neural voices via edge-tts. No
# account or API key needed, just outbound internet access. The service has
# no documented hard length limit, but a single multi-minute request is
# fragile in practice, so the script is split into chunks, each synthesized
# separately, then stitched into one file with ffmpeg.
# --------------------------------------------------------------------------

def _split_for_tts(text: str, max_chars: int = TTS_MAX_CHARS) -> list[str]:
    """Splits `text` into chunks no longer than `max_chars`, breaking on
    paragraph boundaries where possible and falling back to sentence
    boundaries for any single paragraph that's too long on its own."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current = ""
    for para in paragraphs:
        candidate = f"{current}\n\n{para}" if current else para
        if len(candidate) <= max_chars:
            current = candidate
            continue
        if current:
            chunks.append(current)
            current = ""
        if len(para) <= max_chars:
            current = para
            continue
        for sentence in re.split(r"(?<=[.!?])\s+", para):
            candidate = f"{current} {sentence}".strip()
            if len(candidate) <= max_chars:
                current = candidate
            else:
                if current:
                    chunks.append(current)
                current = sentence
    if current:
        chunks.append(current)
    return chunks


async def _synthesize_chunk(text: str, voice: str, out_path: Path) -> None:
    import edge_tts

    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(out_path))


KOKORO_DIR = APP_DIR / "models"
KOKORO_FILES = {
    "kokoro.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx",
    "voices.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
}


def _offline_chunk(text: str, out_path: Path, voice: str = "am_michael") -> None:
    """Offline voice (Kokoro, runs on this PC). Installs itself and downloads its model (~120 MB) the first time."""
    try:
        from kokoro_onnx import Kokoro
    except ImportError:
        subprocess.run([os.sys.executable, "-m", "pip", "install", "-q", "kokoro-onnx"], check=True, timeout=900)
        from kokoro_onnx import Kokoro
    import urllib.request
    import wave

    import numpy as np

    KOKORO_DIR.mkdir(exist_ok=True)
    for name, url in KOKORO_FILES.items():
        target = KOKORO_DIR / name
        if not target.exists():
            tmp = target.with_suffix(".part")
            urllib.request.urlretrieve(url, tmp)
            tmp.replace(target)
    samples, sr = Kokoro(str(KOKORO_DIR / "kokoro.onnx"), str(KOKORO_DIR / "voices.bin")).create(
        text, voice=voice, speed=1.05, lang="en-us")
    wav_path = Path(out_path).with_suffix(".wav")
    with wave.open(str(wav_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(samples, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_path), str(out_path)], check=True)
    wav_path.unlink(missing_ok=True)


def synthesize_speech(
    text: str, voice: str, output_path: Path, progress: Optional[ProgressCB] = None
) -> Path:
    """Narrates `text` in `voice` (an edge-tts voice id, e.g. "en-GB-RyanNeural")
    and writes the combined audio to `output_path`. Requires ffmpeg on PATH
    when the script is long enough to need more than one chunk."""
    if not text.strip():
        raise VoiceSynthesisError("No script text to synthesize")

    chunks = _split_for_tts(text)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        part_paths = []
        for i, chunk in enumerate(chunks, start=1):
            if progress:
                progress(f"Synthesizing audio part {i}/{len(chunks)}...")
            part_path = tmp_dir / f"part_{i:04d}.mp3"
            try:
                asyncio.run(_synthesize_chunk(chunk, voice, part_path))
            except Exception as exc:
                # Microsoft's free service sometimes refuses (403: old edge-tts or a wrong PC clock).
                # Fall back to the offline voice that runs on this PC, if it can be set up.
                if progress:
                    progress(f"Microsoft's voice refused ({type(exc).__name__}) - using the offline voice instead...")
                try:
                    _offline_chunk(chunk, part_path)
                except Exception as exc2:
                    raise VoiceSynthesisError(
                        f"The voice failed on part {i}/{len(chunks)}: {exc}. Fix: close Wayne Factory, run "
                        "'python -m pip install -U edge-tts', turn on 'Set time automatically' in Windows date & time "
                        f"settings, then start again. (Offline voice also failed: {exc2})") from exc
            part_paths.append(part_path)

        if len(part_paths) == 1:
            # shutil.move, not Path.replace()/os.replace() - the temp dir
            # (tempfile.TemporaryDirectory) lands on the OS temp drive, which
            # on Windows is commonly C: even when the project lives on D:.
            # os.replace() maps to Windows' MoveFileEx without the
            # copy-allowed flag, so it hard-fails with WinError 17 on a
            # cross-drive move; shutil.move() falls back to copy+delete when
            # a same-volume rename isn't possible.
            shutil.move(str(part_paths[0]), str(output_path))
            return output_path

        if progress:
            progress("Combining audio parts with ffmpeg...")
        concat_list = tmp_dir / "concat.txt"
        concat_list.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in part_paths), encoding="utf-8"
        )
        result = subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(output_path)],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise VoiceSynthesisError(f"ffmpeg failed to combine audio parts: {result.stderr[-2000:]}")

    return output_path


# --------------------------------------------------------------------------
# Streamlit UI
# --------------------------------------------------------------------------

def render_voiceover_tab():
    with st.sidebar:
        st.header("Voice settings")
        voice_label = st.selectbox("Narrator voice", list(UK_MALE_VOICES.keys()))
        voice_id = UK_MALE_VOICES[voice_label]

    script_source = st.radio(
        "Script source", ["Paste my own script", "Generate one with AI"], horizontal=True
    )

    if script_source == "Paste my own script":
        pasted = st.text_area(
            "Paste your script here", height=300, key="voiceover_pasted_script",
            placeholder="Paste the full script text you want narrated...",
        )
        if st.button("Use this script", type="primary", disabled=not pasted.strip()):
            st.session_state["voiceover_script"] = pasted.strip()
            st.session_state.pop("voiceover_audio_path", None)
        topic = "voiceover"
    else:
        with st.sidebar:
            st.header("Script settings")
            engine = st.radio("Script engine", ["Ollama (local)", "Claude API"])
            if engine == "Ollama (local)":
                model = st.selectbox("Ollama model", ["llama3", "phi3"])
                ollama_host = st.text_input("Ollama host", value=os.environ.get("OLLAMA_HOST", "http://localhost:11434"))
                anthropic_key = ""
            else:
                model = st.selectbox("Claude model", ["claude-sonnet-5-5", "claude-opus-5-5", "claude-haiku-5-5", "claude-sonnet-5"])
                anthropic_key = st.text_input(
                    "Anthropic API key", type="password", value=os.environ.get("ANTHROPIC_API_KEY", "")
                )
                ollama_host = ""

        topic = st.text_input(
            "Psychology topic", value="Cognitive biases and how they quietly shape everyday decisions"
        )
        target_words = st.number_input(
            "Target word count",
            min_value=MIN_TARGET_WORDS,
            max_value=MAX_TARGET_WORDS,
            value=DEFAULT_TARGET_WORDS,
            step=500,
            help="~10,000 words narrates to roughly an hour of audio at a natural speaking pace.",
        )

        if st.button("Generate script", type="primary", disabled=not topic.strip()):
            try:
                if engine == "Ollama (local)":
                    writer = OllamaScriptWriter(model=model, host=ollama_host)
                else:
                    if not anthropic_key:
                        raise ScriptGenerationError("Enter an Anthropic API key in the sidebar first.")
                    writer = ClaudeScriptWriter(api_key=anthropic_key, model=model)

                status = st.empty()
                script = writer.generate_script(
                    topic, target_words=int(target_words), progress=lambda msg: status.info(msg)
                )
                status.empty()
                st.session_state["voiceover_script"] = script
                st.session_state.pop("voiceover_audio_path", None)
            except Exception as exc:
                st.error(str(exc))

    script = st.session_state.get("voiceover_script")
    if script:
        st.subheader(f"Script ({_word_count(script):,} words)")
        st.text_area("Script to narrate", value=script, height=300, key="voiceover_script_display")

        if st.button("Generate voiceover", type="primary"):
            try:
                VOICEOVER_OUTPUT_DIR.mkdir(exist_ok=True)
                out_name = re.sub(r"[^\w\s-]", "", topic).strip().lower().replace(" ", "-")[:60] or "voiceover"
                out_path = VOICEOVER_OUTPUT_DIR / f"{out_name}.mp3"

                status = st.empty()
                synthesize_speech(script, voice_id, out_path, progress=lambda msg: status.info(msg))
                status.empty()
                st.session_state["voiceover_audio_path"] = str(out_path)
            except Exception as exc:
                st.error(str(exc))

        audio_path = st.session_state.get("voiceover_audio_path")
        if audio_path and Path(audio_path).exists():
            st.audio(audio_path)
            with open(audio_path, "rb") as f:
                st.download_button("Download voiceover (.mp3)", f.read(), file_name=Path(audio_path).name)


def main():
    # Imported here rather than at module level so anything that only needs
    # this file's script-writer/TTS classes (e.g. the web dashboard's studio
    # API) doesn't have to pull in shotsource's heavier dependencies
    # (opencv, sentence-transformers) just to import this module.
    from shotsource.streamlit_ui import render_media_finder_tab

    st.set_page_config(page_title="Content Studio", page_icon=":clapper:", layout="wide")

    st.title("Content Studio")
    st.caption("Voiceover generation and openly-licensed media sourcing, in one dashboard.")

    tab_voice, tab_media = st.tabs(["Voiceover Generator", "Media Finder"])
    with tab_voice:
        render_voiceover_tab()
    with tab_media:
        render_media_finder_tab()


if __name__ == "__main__":
    main()
