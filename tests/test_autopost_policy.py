"""Unit tests for YouTube 2026-2027 autopost compliance policy, chapters fix, and queue validation."""
from __future__ import annotations

import datetime as dt
import sys
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "autopost"))

import policy  # noqa: E402
import post  # noqa: E402

TZ = ZoneInfo("Europe/Tirane")


def _vid(
    channel: str,
    at_iso: str,
    title: str = "Clean Science Video #shorts",
    desc: str = "Educational explainer.",
    *,
    long: bool = False,
    tmpl: str = "world",
) -> dict:
    return {
        "channel": channel,
        "at": dt.datetime.fromisoformat(at_iso).replace(tzinfo=TZ),
        "long": long,
        "up": {"title": title, "description": desc},
        "opening_template": tmpl,
    }


class TestAutopostPolicy(unittest.TestCase):
    def test_clean_item_passes(self):
        rep = policy.check_item_content("One Unwashed Dish Saved 500 Million Lives 🧪 #shorts", "History story.")
        self.assertTrue(rep.ok, rep.errors)

    def test_blocks_banned_knife_emoji(self):
        rep = policy.check_item_content("One Scalpel Cut Solved a Mystery 🔪 #shorts", "desc")
        self.assertFalse(rep.ok)
        self.assertTrue(any("🔪" in e for e in rep.errors))

    def test_blocks_banned_blood_and_skull_crossbones_emojis(self):
        for emoji in ("🩸", "☠"):
            rep = policy.check_item_content(f"History Mystery {emoji} #shorts", "desc")
            self.assertFalse(rep.ok, f"Expected {emoji} to be blocked")

    def test_blocks_macabre_distressing_title(self):
        rep = policy.check_item_content("His Family Let His Body Rot to Keep Doctors Away #shorts", "desc")
        self.assertFalse(rep.ok)
        self.assertTrue(any("macabre" in e.lower() or "distressing" in e.lower() for e in rep.errors))

    def test_blocks_awake_for_whole_surgery(self):
        rep = policy.check_item_content("Christmas 1809: She Was Awake for the Whole Surgery #shorts", "desc")
        self.assertFalse(rep.ok)

    def test_blocks_actionable_financial_advice(self):
        rep = policy.check_item_content("Buy This Stock Today for Guaranteed Returns", "Invest now.")
        self.assertFalse(rep.ok)
        self.assertTrue(any("financial advice" in e.lower() for e in rep.errors))

    def test_allows_not_financial_advice_disclaimer(self):
        rep = policy.check_item_content(
            "Why Starbucks Holds More Cash Than Most US Banks #shorts",
            "Educational breakdown. Not financial advice.",
        )
        self.assertTrue(rep.ok, rep.errors)

    def test_blocks_actionable_medical_advice(self):
        rep = policy.check_item_content("Miracle Cure for Everything", "Stop taking your medication right now.")
        self.assertFalse(rep.ok)
        self.assertTrue(any("medical advice" in e.lower() for e in rep.errors))

    def test_caps_shorts_at_two_per_channel_per_day(self):
        vids = [
            _vid("what-if-lab", "2026-12-26T09:00", "Short One #shorts", tmpl="world"),
            _vid("what-if-lab", "2026-12-26T14:00", "Short Two #shorts", tmpl="drop"),
            _vid("what-if-lab", "2026-12-26T19:00", "Short Three #shorts", tmpl="versus_scale"),
        ]
        rep = policy.validate_schedule(vids)
        self.assertFalse(rep.ok)
        self.assertTrue(any("Exceeds 2 Shorts/day" in e for e in rep.errors))

    def test_allows_two_shorts_plus_one_long_same_day(self):
        vids = [
            _vid("how-they-profit", "2026-12-27T09:00", "Short One #shorts", tmpl="price_split"),
            _vid("how-they-profit", "2026-12-27T14:00", "Short Two #shorts", tmpl="versus_scale"),
            _vid("how-they-profit", "2026-12-27T18:00", "How McDonald's Collects $10.4B in Rent", long=True, tmpl="counter"),
        ]
        rep = policy.validate_schedule(vids)
        self.assertTrue(rep.ok, rep.errors)

    def test_enforces_cross_channel_stagger_30_minutes(self):
        vids = [
            _vid("what-if-lab", "2026-12-26T09:00", "Space Short #shorts", tmpl="versus_scale"),
            _vid("how-they-profit", "2026-12-26T09:15", "Business Short #shorts", tmpl="price_split"),
        ]
        rep = policy.validate_schedule(vids)
        self.assertFalse(rep.ok)
        self.assertTrue(any("stagger" in e.lower() for e in rep.errors))

    def test_allows_cross_channel_stagger_45_minutes(self):
        vids = [
            _vid("what-if-lab", "2026-12-26T09:00", "Space Short #shorts", tmpl="versus_scale"),
            _vid("how-they-profit", "2026-12-26T09:45", "Business Short #shorts", tmpl="price_split"),
        ]
        rep = policy.validate_schedule(vids)
        self.assertTrue(rep.ok, rep.errors)

    def test_blocks_duplicate_opening_template_same_channel_day(self):
        vids = [
            _vid("how-they-profit", "2026-12-26T09:00", "Starbucks Float #shorts", tmpl="price_split"),
            _vid("how-they-profit", "2026-12-26T17:00", "Buffet Math #shorts", tmpl="price_split"),
        ]
        rep = policy.validate_schedule(vids)
        self.assertFalse(rep.ok)
        self.assertTrue(any("Duplicate opening template" in e for e in rep.errors))

    def test_synthetic_media_defaults_false_under_may_2026_rules(self):
        self.assertFalse(policy.synthetic_media_flag({"SLUG": "x", "UPLOAD": {"title": "t"}}))
        self.assertTrue(policy.synthetic_media_flag({"CONTAINS_SYNTHETIC_MEDIA": True}))
        b = post.body(
            {
                "channel": "what-if-lab",
                "at": dt.datetime(2026, 12, 26, 9, 0, tzinfo=TZ),
                "long": False,
                "synthetic_media": False,
                "up": {"title": "Test", "description": "Desc", "tags": []},
            },
            "on",
            dt.datetime(2026, 12, 25, 9, 0, tzinfo=TZ),
        )
        self.assertFalse(b["status"]["containsSyntheticMedia"])

    def test_apply_chapters_replaces_placeholder_cleanly(self):
        desc = "Intro text.\n\n{CHAPTERS}\n\nSources: SEC 10-K."
        chaps = ["0:00 Intro", "1:10 Part 1", "3:45 Part 2"]
        out = post.apply_chapters(desc, chaps)
        self.assertNotIn("{CHAPTERS}", out)
        self.assertIn("0:00 Intro\n1:10 Part 1\n3:45 Part 2", out)
        self.assertEqual(out.count("0:00 Intro"), 1)

    def test_blocks_skull_emoji_and_empty_description_and_chapters(self):
        rep_skull = policy.check_item_content("Mystery of the Deep 💀", "Clean science breakdown.")
        self.assertFalse(rep_skull.ok)
        rep_empty = policy.check_item_content("Clean Science Title", "   ")
        self.assertFalse(rep_empty.ok)
        rep_ch = policy.check_item_content("Clean Long Title", "Intro\n\n{CHAPTERS}", allow_chapters_placeholder=False)
        self.assertFalse(rep_ch.ok)

    def test_blocks_duplicate_custom_or_cinematic_template_same_day(self):
        vids = [
            _vid("what-if-lab", "2026-12-29T09:00", "Short A", tmpl="custom"),
            _vid("what-if-lab", "2026-12-29T17:00", "Short B", tmpl="custom"),
        ]
        rep = policy.validate_schedule(vids)
        self.assertFalse(rep.ok)
        self.assertTrue(any("Duplicate opening template" in e for e in rep.errors))

    def test_enforces_focus_channel_freeze(self):
        vids = [
            _vid("what-if-lab", "2026-12-29T09:00", "Focused Science", tmpl="sim:a"),
            _vid("how-they-profit", "2026-12-29T12:00", "Frozen Channel Video", tmpl="sim:b"),
        ]
        rep = policy.validate_schedule(vids, focus_channel="what-if-lab")
        self.assertFalse(rep.ok)
        self.assertTrue(any("frozen" in e.lower() for e in rep.errors))

    def test_live_queue_passes_policy_for_dec26_onward(self):
        dec26_start = dt.datetime(2026, 12, 26, 0, 0, tzinfo=TZ)
        mode, vids = post.load_queue(strict=False, now=dec26_start)
        self.assertIn(mode, ("on", "off"))  # the owner pauses and restarts it
        self.assertFalse([v for v in vids if v["channel"] in post.STOPPED])
        future = [v for v in vids if v["at"] >= dec26_start]
        self.assertGreaterEqual(len(future), 5)
        self.assertTrue(all(v["channel"] == "what-if-lab" for v in future))
        rep = policy.validate_schedule(future, focus_channel="what-if-lab")
        self.assertTrue(rep.ok, rep.errors)


if __name__ == "__main__":
    unittest.main()
