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
from video_studio.brand import BRAND_DUR, shift_srt, synth_brand_audio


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

    def test_cardless_timeline(self):
        tl = dict(
            fps=30,
            total_frames=90,
            sections=[dict(id="ch1", kind="manim", vstart=0, vend=3)],
            clips=[
                dict(scene="A", start=0, dur=1, src="clips/A.mp4"),
                dict(scene="B", start=1, dur=2, src="clips/B.mp4"),
            ],
        )
        segments = partition_segments(tl, Path("build"))
        self.assertEqual([s["kind"] for s in segments], ["manim", "manim"])
        self.assertEqual([(s["start_frame"], s["end_frame"]) for s in segments],
                         [(0, 29), (30, 89)])
        # An `open` section that is a Manim scene (not a card) must not be treated as a title card.
        tl_open_manim = dict(
            fps=30,
            total_frames=60,
            sections=[dict(id="open", kind="manim", vstart=0, vend=2)],
            clips=[dict(scene="OpenScene", start=0, dur=2, src="clips/OpenScene.mp4")],
        )
        segs = partition_segments(tl_open_manim, Path("build"))
        self.assertEqual([s["kind"] for s in segs], ["manim"])
        self.assertEqual(segs[0]["id"], "OpenScene")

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
        self.assertFalse((self.project / "v1/out").exists())
        self.assertEqual((self.project / "out/demo.mp4").read_bytes(), b"original")
        (self.project / "out/demo-v2_cover.png").touch()
        with patch("builtins.print") as output:
            studio.cmd_list()
        self.assertEqual([call.args[0].strip() for call in output.call_args_list],
                         ["demo", "v1  时间线 · 成片", "v2  封面", "v10  暂无产物"])
        for name in ("demo", "demo/v1", "demo-v1"):
            p = common.Project(name)
            self.assertEqual(p.id, "demo/v1")
            self.assertEqual(p.name, "demo")
            self.assertEqual(p.out, self.project / "out")
            self.assertEqual(p.load("timeline.json")["name"], p.name)
            self.assertEqual((p.out / "demo.mp4").read_bytes(), b"original")
        for name in ("demo/v2", "demo-v2"):
            p = common.Project(name)
            self.assertEqual(p.name, "demo-v2")
            self.assertEqual(p.out, self.project / "out")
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


class BrandTests(unittest.TestCase):
    def test_shift_srt(self):
        with TemporaryDirectory() as tmp:
            src = Path(tmp) / "in.srt"
            out = Path(tmp) / "out.srt"
            src.write_text(
                "1\n00:00:04,600 --> 00:00:06,250\n盯着这条曲线：y = sin(x + φ)\n\n"
                "2\n00:01:58,750 --> 00:02:01,000\n下一句\n",
                encoding="utf-8",
            )
            count = shift_srt(src, out, BRAND_DUR)
            self.assertEqual(count, 2)
            text = out.read_text(encoding="utf-8")
            self.assertIn("00:00:11,100 --> 00:00:12,750", text)
            self.assertIn("00:02:05,250 --> 00:02:07,500", text)
            self.assertNotIn("||", text)

    def test_brand_intro_default_and_override(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            p_def = root / "def"
            p_def.mkdir()
            (p_def / "script.md").write_text("---\ntitle: 默认\n---\n## a\n你好\n", encoding="utf-8")
            p_on = root / "on"
            p_on.mkdir()
            (p_on / "script.md").write_text("---\ntitle: 开启\nbrand_intro: true\n---\n## a\n你好\n", encoding="utf-8")
            with patch.object(common, "PROJECTS", root):
                self.assertEqual(common.Project("def").script.get("brand_intro"), "false")
                self.assertEqual(common.Project("on").script.get("brand_intro"), "true")

    def test_synth_brand_audio(self):
        import wave
        import numpy as np

        with TemporaryDirectory() as tmp:
            wav = Path(tmp) / "brand.wav"
            res = synth_brand_audio(wav, force=True)
            self.assertEqual(res, wav)
            self.assertTrue(wav.exists())
            with wave.open(str(wav), "rb") as wf:
                self.assertEqual(wf.getnchannels(), 2)
                self.assertEqual(wf.getframerate(), 48000)
                dur = wf.getnframes() / wf.getframerate()
                self.assertAlmostEqual(dur, BRAND_DUR, delta=0.05)
                samples = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64)
            self.assertTrue(np.all(np.isfinite(samples)))
            rms = float(np.sqrt(np.mean((samples / 32768.0) ** 2)))
            self.assertGreater(rms, 0.02)
            self.assertLess(rms, 0.5)
