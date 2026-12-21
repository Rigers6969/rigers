"""Build a template Short from scenes of a finished long episode (same narration, same checked facts).

In a Short's spec.py:
    from shortcut import episode
    src = episode("fl01_semmelweis")
    SCENES = src.pick(0, 1, 2, 3, 4)          # scene numbers as in the episode's plan.json
    globals().update(src.look())             # THEME / FONT_MAP / MUSIC / BPM / CRF of the episode
"""
import copy
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Episode:
    def __init__(self, mod):
        self.m = mod

    def pick(self, *idx):
        out = [copy.deepcopy(self.m.SCENES[i]) for i in idx]
        out[0]["lead"] = 0.05
        return out

    def look(self):
        return {k: getattr(self.m, k) for k in ("THEME", "FONT_MAP", "MUSIC", "BPM", "CRF") if hasattr(self.m, k)}


def episode(folder):
    p = ROOT / folder / "spec.py"
    sp = importlib.util.spec_from_file_location(f"ep_{folder}", p)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return Episode(m)
