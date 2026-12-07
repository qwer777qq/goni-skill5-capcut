import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills/skill5-capcut'
SPEC = importlib.util.spec_from_file_location('export_capcut', SKILL / 'scripts/export_capcut.py')
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ExportTests(unittest.TestCase):
    def plan(self):
        return json.loads((SKILL / 'examples/plan.json').read_text(encoding='utf-8'))

    def test_export_cuts_silence_and_emphasis(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / '한글 폴더'
            self.assertEqual(MODULE.export(self.plan(), target), 9)
            self.assertIn('00:00:05,000 --> 00:00:07,000', (target / 'captions.srt').read_text(encoding='utf-8'))
            self.assertEqual((target / 'caption_bar_intervals.csv').read_text(encoding='utf-8-sig').splitlines(), ['start,end', '0.5,4.0'])
            self.assertIn('2,10.0,14.0,4.0,8.0', (target / 'cuts.csv').read_text(encoding='utf-8-sig'))
            with self.assertRaises(FileExistsError):
                MODULE.export(self.plan(), target)

    def test_reject_bad_times_before_output(self):
        for value in [float('nan'), float('inf'), -1, True]:
            plan = self.plan()
            plan['captions'][0]['start'] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                MODULE.prepare(plan)

    def test_overlap_rejected(self):
        plan = self.plan()
        plan['captions'][1]['start'] = 2
        with self.assertRaises(ValueError):
            MODULE.prepare(plan)

    def test_source_and_final_duration_mismatch(self):
        plan = self.plan()
        plan['duration'] = 10
        with self.assertRaises(ValueError):
            MODULE.prepare(plan)

    def test_carry_and_short_caption(self):
        self.assertEqual(MODULE.timestamp(59.9999), '00:01:00,000')
        self.assertEqual(MODULE.timestamp(3599.9999), '01:00:00,000')
        plan = self.plan()
        plan['captions'][0]['end'] = 0.5001
        with self.assertRaises(ValueError):
            MODULE.prepare(plan)

    def test_csv_formula_and_multiline_srt(self):
        plan = self.plan()
        plan['captions'][0]['text'] = '=예시\n둘째 줄'
        files = MODULE.prepare(plan)
        self.assertIn("'=예시", files['captions.csv'])
        self.assertIn('=예시\n둘째 줄', files['captions.srt'])


if __name__ == '__main__':
    unittest.main()
