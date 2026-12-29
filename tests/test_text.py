import unittest

from tamil_eval_scorer.text import (
    classify,
    invalid_sequences,
    repeated_phrases,
    repeated_words,
    script_counts,
    sentences,
    words,
)


class TestWords(unittest.TestCase):
    def test_words_strip_punctuation(self):
        self.assertEqual(words("வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?"),
                         ["வணக்கம்", "நீங்கள்", "எப்படி", "இருக்கிறீர்கள்"])

    def test_classify_each_script(self):
        self.assertEqual(classify("தமிழ்"), "tamil")
        self.assertEqual(classify("hello"), "latin")
        self.assertEqual(classify("தமிழ்abc"), "mixed")
        self.assertEqual(classify("2026"), "number")

    def test_script_counts(self):
        counts = script_counts(["தமிழ்", "hello", "தமிழ்", "42"])
        self.assertEqual(counts["tamil"], 2)
        self.assertEqual(counts["latin"], 1)
        self.assertEqual(counts["number"], 1)

    def test_sentences_split_on_full_stops(self):
        text = "முதல் வாக்கியம். இரண்டாவது வாக்கியம்! மூன்றாவது?"
        self.assertEqual(len(sentences(text)), 3)

    def test_decimal_point_is_not_a_sentence_break(self):
        text = "விலை 9.30 டாலர். அது மலிவானது."
        self.assertEqual(len(sentences(text)), 2)


class TestInvalidSequences(unittest.TestCase):
    def test_clean_tamil_has_no_problems(self):
        self.assertEqual(invalid_sequences("நான் பள்ளிக்குச் செல்கிறேன்."), [])

    def test_standalone_vowel_sign_is_flagged(self):
        # A dependent aa sign with a space before it.
        problems = invalid_sequences("வணக்கம் \u0bbe")
        self.assertEqual(len(problems), 1)

    def test_sign_after_pulli_is_flagged(self):
        problems = invalid_sequences("க்\u0bbe")
        self.assertTrue(any("pulli" in p for p in problems))

    def test_double_pulli_is_flagged(self):
        problems = invalid_sequences("க்\u0bcd")
        self.assertTrue(problems)

    def test_aytham_needs_a_letter_after_it(self):
        self.assertTrue(invalid_sequences("அஃ "))
        self.assertEqual(invalid_sequences("அஃது சரியானது."), [])


class TestRepetition(unittest.TestCase):
    def test_repeated_words_back_to_back(self):
        self.assertEqual(repeated_words(["a", "b", "b", "c"]), ["b"])
        self.assertEqual(repeated_words(["a", "b", "c"]), [])

    def test_repeated_phrases(self):
        word_list = "உணவு நன்றாக இருந்தது உணவு நன்றாக இருந்தது".split()
        self.assertIn("உணவு நன்றாக இருந்தது", repeated_phrases(word_list))

    def test_short_text_has_no_repeated_phrases(self):
        self.assertEqual(repeated_phrases(["a", "b"]), [])


if __name__ == "__main__":
    unittest.main()
