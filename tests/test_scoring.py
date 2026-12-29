import unittest

from tamil_eval_scorer.scoring import analyse, score_text

FORMAL = ("பருவமழை விவசாயத்திற்கு முக்கியமானது. ஏனெனில் பயிர்களுக்கு நீர் "
          "தேவைப்படுகிறது. மேலும் நிலத்தடி நீர் மட்டம் உயர்கிறது. "
          "எனவே மழை குறைந்தால் இழப்பு ஏற்படும்.")
COLLOQUIAL = "ஏய், நான் இப்போ வந்தேன். ரொம்ப பசிக்குது. சீக்கிரம் வா."
TANGLISH = "Naan ippo vandhen. Romba pasikkudhu. Seekiram vaanga."


class TestPurity(unittest.TestCase):
    def test_all_tamil_scores_full_purity(self):
        self.assertEqual(analyse(FORMAL).purity, 100.0)

    def test_all_english_scores_zero_purity_and_register(self):
        result = analyse("This answer is in English only. It has no Tamil.")
        self.assertEqual(result.purity, 0.0)
        self.assertEqual(result.register_score, 0.0)
        self.assertLess(result.overall, 50)

    def test_tanglish_words_are_named(self):
        result = analyse(TANGLISH, "colloquial")
        self.assertIn("ippo", [w.lower() for w in result.tanglish_words])
        self.assertIn("romba", [w.lower() for w in result.tanglish_words])
        self.assertEqual(result.purity, 0.0)

    def test_numbers_do_not_hurt_purity(self):
        result = analyse("மொத்தம் 48 வீடுகள் உள்ளன. மேலும் 12 கடைகள் உள்ளன.")
        self.assertEqual(result.purity, 100.0)
        self.assertEqual(result.number_words, 2)


class TestRegister(unittest.TestCase):
    def test_formal_text_scores_high_for_formal_target(self):
        result = analyse(FORMAL, "formal")
        self.assertGreaterEqual(result.register_score, 90)

    def test_colloquial_text_scores_low_for_formal_target(self):
        result = analyse(COLLOQUIAL, "formal")
        self.assertLess(result.register_score, 50)

    def test_colloquial_text_scores_high_for_colloquial_target(self):
        result = analyse(COLLOQUIAL, "colloquial")
        self.assertGreaterEqual(result.register_score, 90)

    def test_any_target_rewards_consistency(self):
        formal_any = analyse(FORMAL, "any").register_score
        colloquial_any = analyse(COLLOQUIAL, "any").register_score
        self.assertGreaterEqual(formal_any, 90)
        self.assertGreaterEqual(colloquial_any, 90)

    def test_no_markers_scores_neutral(self):
        result = analyse("பூனை தூங்குகிறது.", "formal")
        # தூங்குகிறது ends with a formal suffix, so use a marker-free line.
        result = analyse("பூனை தூங்கும்.", "formal")
        self.assertEqual(result.register_score, 60.0)

    def test_mixed_address_is_penalised(self):
        mixed = analyse("நீங்கள் வாருங்கள். நீ சொல்லுடா.", "formal")
        self.assertTrue(any("mixed" in note for note in mixed.notes))

    def test_bad_register_name_raises(self):
        with self.assertRaises(ValueError):
            analyse(FORMAL, "posh")


class TestFluencyAndCorrectness(unittest.TestCase):
    def test_repeated_sentence_lowers_fluency(self):
        result = analyse("உணவு நன்றாக இருந்தது. உணவு நன்றாக இருந்தது.",
                         "colloquial")
        self.assertLess(result.fluency, 100)
        self.assertTrue(any("repeated" in note for note in result.notes))

    def test_missing_final_punctuation_lowers_correctness(self):
        result = analyse("நான் நாளை வருவேன்")
        self.assertEqual(result.correctness, 90.0)

    def test_invalid_sequence_lowers_correctness(self):
        result = analyse("வணக்கம் \u0bbe நண்பர்களே.")
        self.assertLess(result.correctness, 100)
        self.assertTrue(result.invalid)

    def test_empty_text_scores_zero_overall(self):
        result = analyse("")
        self.assertEqual(result.word_count, 0)
        self.assertEqual(result.fluency, 0.0)

    def test_score_text_matches_analyse(self):
        self.assertAlmostEqual(score_text(FORMAL), analyse(FORMAL).overall)

    def test_grades_follow_the_bands(self):
        self.assertEqual(analyse(FORMAL).grade, "strong")
        self.assertEqual(analyse("Hello there friend.").grade, "poor")


if __name__ == "__main__":
    unittest.main()
