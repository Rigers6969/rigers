"""The Forgotten Lab Short #2 - a scalpel cut solved the mystery. Scenes from fl01_semmelweis."""
from shortcut import episode
src = episode("fl01_semmelweis")
globals().update(src.look())
SCENES = src.pick(23, 24, 25, 26, 27)
SLUG = "the-forgotten-lab-short-002-the-scalpel"
TITLE = "A scalpel cut solved a deadly mystery"
HOOK = "One scalpel cut solved a deadly mystery"
CHANNEL = "THE FORGOTTEN LAB"
VOICE = "kokoro:bm_george@1.0"
UPLOAD = {"title": "One Scalpel Cut Solved a Deadly Medical Mystery 🔪 #shorts",
          "description": "Vienna, 1847. A doctor's friend died after a tiny cut, and it explained why mothers were dying.\n\nFull story on the channel: The Doctor They Locked Away for Saying 'Wash Your Hands'.\n\n#history #semmelweis #medicine #forgottenhistory #shorts",
          "tags": ["semmelweis", "history", "medical history", "germs", "forgotten history", "the forgotten lab"],
          "pinned": "Doctors went straight from autopsies to patients. Can you imagine? 👇"}
