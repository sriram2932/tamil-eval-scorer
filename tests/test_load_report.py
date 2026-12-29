import json
import tempfile
import unittest
from pathlib import Path

from tamil_eval_scorer.load import load_items
from tamil_eval_scorer.report import (
    batch_report,
    compare_report,
    score_items,
    single_report,
    summarise,
)
from tamil_eval_scorer.scoring import analyse

SAMPLE = (Path(__file__).resolve().parent.parent
          / "data" / "sample_responses.csv")


class TestLoad(unittest.TestCase):
    def test_sample_file_loads_clean(self):
        items, problems = load_items(SAMPLE)
        self.assertEqual(problems, [])
        self.assertEqual(len(items), 12)
        self.assertEqual({i.model for i in items}, {"model-a", "model-b"})

    def test_csv_problems_are_collected_with_line_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text(
                "id,model,target_register,text\n"
                "x1,m,formal,\n"
                "x2,m,posh,வணக்கம் நண்பர்களே.\n",
                encoding="utf-8")
            items, problems = load_items(path)
        self.assertEqual(items, [])
        self.assertEqual(len(problems), 2)
        self.assertIn("line 2", problems[0])
        self.assertIn("line 3", problems[1])

    def test_missing_text_column_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text("id,model\nx1,m\n", encoding="utf-8")
            items, problems = load_items(path)
        self.assertEqual(items, [])
        self.assertTrue(any("text column" in p for p in problems))

    def test_json_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "in.json"
            path.write_text(json.dumps(
                [{"id": "j1", "model": "m", "text": "வணக்கம் நண்பர்களே."}],
                ensure_ascii=False), encoding="utf-8")
            items, problems = load_items(path)
        self.assertEqual(problems, [])
        self.assertEqual(items[0].target_register, "formal")

    def test_duplicate_ids_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dup.csv"
            path.write_text(
                "id,text\nx1,வணக்கம் நண்பர்களே.\nx1,மீண்டும் வணக்கம்.\n",
                encoding="utf-8")
            _, problems = load_items(path)
        self.assertTrue(any("duplicate" in p for p in problems))

    def test_unsupported_type_is_reported(self):
        items, problems = load_items("whatever.txt")
        self.assertEqual(items, [])
        self.assertTrue(problems)


class TestReports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        items, problems = load_items(SAMPLE)
        assert not problems
        cls.scored = score_items(items)

    def test_model_a_beats_model_b_on_the_sample(self):
        summaries = summarise(self.scored)
        self.assertEqual(summaries[0].model, "model-a")
        self.assertGreater(summaries[0].overall, summaries[1].overall)

    def test_batch_csv_has_a_header_and_one_row_each(self):
        lines = batch_report(self.scored, "csv").splitlines()
        self.assertEqual(len(lines), 13)
        self.assertTrue(lines[0].startswith("id,model,"))

    def test_batch_json_round_trips(self):
        payload = json.loads(batch_report(self.scored, "json"))
        self.assertEqual(len(payload), 12)
        self.assertIn("overall", payload[0])

    def test_compare_text_names_both_models(self):
        text = compare_report(self.scored, "text")
        self.assertIn("model-a", text)
        self.assertIn("model-b", text)

    def test_compare_markdown_is_a_table(self):
        text = compare_report(self.scored, "md")
        self.assertIn("| model |", text)

    def test_single_report_json(self):
        payload = json.loads(single_report(analyse("வணக்கம் நண்பர்களே."), "json"))
        self.assertEqual(payload["tamil_words"], 2)


if __name__ == "__main__":
    unittest.main()
