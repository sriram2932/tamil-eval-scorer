import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from tamil_eval_scorer.cli import main

SAMPLE = str(Path(__file__).resolve().parent.parent
             / "data" / "sample_responses.csv")
FORMAL = ("மேலும் விவரங்கள் தேவைப்பட்டால் கேளுங்கள். "
          "எனவே நீங்கள் கவலைப்பட வேண்டாம்.")


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class TestCli(unittest.TestCase):
    def test_check_text(self):
        code, out, _ = run(["check", "--text", FORMAL])
        self.assertEqual(code, 0)
        self.assertIn("Overall:", out)

    def test_check_min_score_exit_1(self):
        code, _, _ = run(["check", "--text", "Hello friend.",
                          "--min-score", "70"])
        self.assertEqual(code, 1)

    def test_check_without_input_is_exit_2(self):
        code, _, err = run(["check"])
        self.assertEqual(code, 2)
        self.assertIn("--text or --file", err)

    def test_batch_and_compare_on_sample(self):
        code, out, _ = run(["batch", SAMPLE])
        self.assertEqual(code, 0)
        self.assertIn("a1 [model-a]", out)
        code, out, _ = run(["compare", SAMPLE, "--format", "csv"])
        self.assertEqual(code, 0)
        self.assertIn("model-a,6,", out)

    def test_batch_min_score_exit_1(self):
        code, _, _ = run(["batch", SAMPLE, "--min-score", "70"])
        self.assertEqual(code, 1)

    def test_validate_sample(self):
        code, out, _ = run(["validate", SAMPLE])
        self.assertEqual(code, 0)
        self.assertIn("12 response(s)", out)

    def test_missing_file_is_exit_2(self):
        code, _, _ = run(["batch", "no-such-file.csv"])
        self.assertEqual(code, 2)

    def test_template_prints_csv(self):
        code, out, _ = run(["template"])
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("id,model,target_register,text"))


if __name__ == "__main__":
    unittest.main()
