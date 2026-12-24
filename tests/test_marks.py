import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import common
from manim_render import timing_for
from timeline import build_timeline
from verify_timeline import audit


class MarkTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.folder = root / "demo"
        self.folder.mkdir()
        self.path = self.folder / "script.md"
        self.path.write_text("""## title
@card Intro
## first
@manim Scene
@hold 1
## second
@manim Scene
甲
@mark probe
@sfx click 0.2 at=probe
@sfx pop 0.3
乙
""")
        with patch.object(common, "PROJECTS", root):
            self.project = common.Project("demo")

    def build(self, t):
        self.project.path("tts", "second.json").write_text(json.dumps(
            {"chars": [[0, 1, 0, 0.5], [1, 2, t, t + 0.5]]}))
        with patch("timeline.ffprobe_dur", return_value=5):
            return build_timeline(self.project)

    def test_retiming_and_merged_clip(self):
        for time in (1, 3):
            tl = self.build(time)
            section = tl["sections"][-1]
            clip = tl["clips"][0]
            self.assertGreater(clip["start"], 0)
            self.assertEqual(clip["sections"], ["first", "second"])
            at = section["start"] + time
            self.assertAlmostEqual(section["sfx"][0]["at"], at + 0.2)
            self.assertAlmostEqual(section["sfx"][1]["at"], section["start"] + 0.3)
            self.assertAlmostEqual(timing_for(tl, clip)["marks"]["probe"], at - clip["start"])
            self.assertFalse(audit(self.project.script, tl)["errors"])

    def test_invalid_script(self):
        for text in ("@mark a", "@mark a\n甲\n@mark a\n乙", "@sfx click at=missing",
                     "@sfx pop nan", "@mark a\n甲\n## next\n@sfx click at=a"):
            with self.subTest(text=text), self.assertRaises(SystemExit):
                self.path.write_text("## start\n" + text)
                common.parse_script(self.path)

    def test_no_fallback_for_missing_timestamp(self):
        self.project.path("tts", "second.json").write_text('{"chars":[]}')
        with patch("timeline.ffprobe_dur", return_value=5), self.assertRaises(SystemExit):
            build_timeline(self.project)

    def test_invalid_offset(self):
        with self.assertRaises(SystemExit):
            self.build(4.9)

    def test_audit_detects_stale_events_and_bad_captions(self):
        tl = self.build(1)
        tl["sections"][-1]["sfx"][0]["at"] += 1
        tl["captions"][0]["text"] += "||"
        self.assertEqual(len(audit(self.project.script, tl)["errors"]), 2)
