import unittest

from ai_video_studio.subtitles import build_srt, format_timestamp, split_script


class TestSplitScript(unittest.TestCase):
    def test_split_by_lines(self):
        self.assertEqual(
            split_script("第一句。\n第二句。\n"),
            ["第一句。", "第二句。"],
        )

    def test_split_by_punctuation(self):
        self.assertEqual(
            split_script("真的吗？是的！走吧。"),
            ["真的吗？", "是的！", "走吧。"],
        )

    def test_empty_lines_ignored(self):
        self.assertEqual(split_script("\n\n只有一句\n\n"), ["只有一句"])

    def test_long_segment_split(self):
        text = "这是一个很长的句子，" * 10 + "到此结束。"
        parts = split_script(text)
        self.assertGreater(len(parts), 1)
        self.assertTrue(all(len(p) <= 60 for p in parts))


class TestSrt(unittest.TestCase):
    def test_format_timestamp(self):
        self.assertEqual(format_timestamp(0), "00:00:00,000")
        self.assertEqual(format_timestamp(61.5), "00:01:01,500")
        self.assertEqual(format_timestamp(3661.25), "01:01:01,250")

    def test_build_srt_with_pad(self):
        srt = build_srt(["你好。", "再见。"], [2.0, 1.0], pad=0.5)
        self.assertIn("00:00:00,000 --> 00:00:02,000", srt)
        self.assertIn("00:00:02,500 --> 00:00:03,500", srt)
        self.assertIn("你好。", srt)

    def test_build_srt_mismatch(self):
        with self.assertRaises(ValueError):
            build_srt(["一句"], [1.0, 2.0])


if __name__ == "__main__":
    unittest.main()
