import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import common
import studio
from timeline import _srt
from video_studio.composition import escape_ass_text, fmt_ass_time, partition_segments


class CompositionTests(unittest.TestCase):
    def setUp(self):
        self.timeline = dict(fps=30, total_frames=90, sections=[
            dict(id="open", vstart=0, vend=1),
            dict(id="close", vstart=2, vend=3),
        ], clips=[dict(scene="A", start=1, dur=1, src="clips/A.mp4")])

    def test_frame_boundaries(self):
        segments = partition_segments(self.timeline, Path("build"))
        self.assertEqual([(s["start_frame"], s["end_frame"]) for s in segments],
                         [(0, 29), (30, 59), (60, 89)])
        self.assertEqual(segments[1]["src"], Path("build/clips/A.mp4"))

    def test_reject_gap_overlap_empty_and_wrong_length(self):
        for start in (0.9, 1.1):
            self.timeline["clips"][0]["start"] = start
            with self.assertRaises(ValueError):
                partition_segments(self.timeline, Path())
        self.timeline["clips"][0].update(start=1, dur=0)
        with self.assertRaises(ValueError):
            partition_segments(self.timeline, Path())
        self.timeline["clips"][0]["dur"] = 1
        self.timeline["total_frames"] += 1
        with self.assertRaises(ValueError):
            partition_segments(self.timeline, Path())

    def test_subtitles(self):
        self.assertEqual(fmt_ass_time(59.999), "0:01:00.00")
        self.assertEqual(escape_ass_text(r"{\a}"), "｛∖a｝")
        self.assertIn("00:01:00,000", _srt([dict(start=59.9999, end=61, text="角")]))


class PipelineTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.enterContext(patch.object(common, "PROJECTS", self.root))
        self.enterContext(patch.object(studio, "PROJECTS", self.root))
        self.project = self.root / "demo"
        self.project.mkdir()
        (self.project / "script.md").write_text(
            "---\ncomposer: compose.py\ncomposer_4k: true\n---\n## a 标题\n二分之一 || 1/2\n")
        for name in ("compose.py", "render_cover.py"):
            (self.project / name).touch()

    def test_list_is_read_only(self):
        with patch("builtins.print") as output:
            studio.cmd_list()
        output.assert_called_once()
        self.assertFalse((self.project / "build").exists())

    def test_script(self):
        line = common.Project("demo").script.sections[0].lines[0]
        self.assertEqual((line.spoken, line.display), ("二分之一", "1/2"))

    def test_new_version_preserves_first_edition(self):
        template = self.root / "_template"
        template.mkdir()
        (template / "script.md").write_text("## a 模板\n第二版\n")
        first = common.Project("demo")
        (first.out / "demo.mp4").write_bytes(b"original")
        first.save("timeline.json", {"name": first.name})
        with patch("builtins.print"):
            studio.cmd_new("demo/v2")
            studio.cmd_new("demo-v10")
        self.assertFalse((self.project / "script.md").exists())
        self.assertFalse((self.root / "demo-v10").exists())
        self.assertFalse((self.project / "v2/build").exists())
        with patch("builtins.print") as output:
            studio.cmd_list()
        self.assertEqual([call.args[0].strip() for call in output.call_args_list],
                         ["demo", "v1  时间线 · 成片", "v2  暂无产物", "v10  暂无产物"])
        for name in ("demo", "demo/v1", "demo-v1"):
            p = common.Project(name)
            self.assertEqual(p.id, "demo/v1")
            self.assertEqual(p.name, "demo")
            self.assertEqual(p.load("timeline.json")["name"], p.name)
            self.assertEqual((p.out / "demo.mp4").read_bytes(), b"original")
        for name in ("demo/v2", "demo-v2"):
            p = common.Project(name)
            self.assertEqual(p.name, "demo-v2")
            self.assertEqual(p.out, self.project / "v2/out")
            self.assertEqual(p.script.sections[0].spoken, "第二版")
        with patch("builtins.print"), self.assertRaises(SystemExit):
            studio.cmd_new("demo-v2")

    def test_invalid_version_paths(self):
        for name in ("../demo", "/demo", "demo/v0", "demo/v2/v3", "demo/../build", "_template/v2"):
            with self.subTest(name=name), patch("builtins.print"), self.assertRaises(SystemExit):
                studio.cmd_new(name)

    def test_all_routes(self):
        for step in ("cmd_voice", "cmd_manim", "cmd_mix", "_props", "_npx", "loudness", "ffprobe_dur"):
            self.enterContext(patch.object(studio, step))
        studio.ffprobe_dur.return_value = 1
        studio.loudness.return_value = {"input_i": -15}
        for args, expected in [([], ["compose.py", "render_cover.py"]),
                               (["--4k"], ["compose.py", "render_cover.py"]),
                               (["--draft"], ["remotion"])]:
            with patch.object(sys, "argv", ["studio", "all", "demo", *args]), patch("subprocess.run") as run:
                run.return_value.returncode = 0
                (self.project / "out").mkdir(exist_ok=True)
                (self.project / "out/demo_draft.mp4").touch()
                studio.main()
                calls = [c.args[0] for c in run.call_args_list]
                self.assertEqual([Path(c[1]).name for c in calls], expected)
                self.assertEqual("--4k" in calls[0], "--4k" in args)
                if "--draft" not in args:
                    self.assertIn("--force", calls[0])
