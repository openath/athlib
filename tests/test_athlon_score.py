"""Unit tests for iaaf_score.py."""
from decimal import Decimal

from unittest import TestCase, main
from athlib.athlon_score import performance, scoring_key, score, unit_name
from athlib.implements import get_implement_weight, get_specific_event_code


class MastersImplementWeightTests(TestCase):
    def test_specific_weight(self):
        self.assertEqual(get_implement_weight('JT', 'M', 'V80'), '400')
        self.assertEqual(get_implement_weight('JT', 'M', 'V85'), '400')

class IaafScoreTests(TestCase):
    """Test suite for the IAAF score calculation module."""

    def test_performance(self):
        """
        Test the function to calculate the required performance for a given
        score.
        """
        self.assertEqual(performance("F", "10000", 915), Decimal('2400.73'))
        self.assertEqual(performance("M", "110H", 973), Decimal('14.01'))
        self.assertEqual(performance("M", "110H", 974), 14)
        self.assertEqual(performance("M", "110H", 974), Decimal('14'))
        self.assertEqual(performance("F", "HJ", 1000), Decimal('1.82'))
        self.assertEqual(performance("M", "WT", 1), Decimal('1.53'))
        self.assertEqual(performance("F", "JT", 700), Decimal('41.68'))
        self.assertEqual(performance("M", "PV", 1284), Decimal('6.16'))

        # You need 1m to score 0, so that's what you get back
        self.assertEqual(performance("M", "PV", 0), 1.0)
        self.assertEqual(performance("M", "PV", -100), 1.0)
        self.assertEqual(performance("M", "NA", 500), None)

        # High jump floating point issue raised by Thor, Norway
        self.assertEqual(performance("M", "HJ", 831), Decimal('2.03'))


    def test_scoring_key(self):
        """
        Test the function to calculate the scoring key from the gender and
        event code.
        """
        self.assertEqual(scoring_key("m", "100"), "M-100")
        self.assertEqual(scoring_key("f", "400h"), "F-400H")
        self.assertEqual(scoring_key("M", "3000SC"), "M-3000SC")
        self.assertEqual(scoring_key("F", "lJ"), "F-LJ")
        self.assertEqual(scoring_key("m", "Hj"), "M-HJ")
        self.assertEqual(scoring_key("f", "jt"), "F-JT")
        self.assertEqual(scoring_key("M", "WT"), "M-WT")

    def test_score(self):
        """Test the function to calculate the score for a given performance."""
        self.assertEqual(score("F", "10000", Decimal('2400')), 915)
        self.assertEqual(score("F", "10000", 2400), 915)
        self.assertEqual(score("M", "110H", Decimal('14.01')), 973)
        self.assertEqual(score("M", "110H", Decimal('14')), 975)
        self.assertEqual(score("M", "110H", 14), 975)
        self.assertEqual(score("F", "HJ", Decimal('1.93')), 1145)
        self.assertEqual(score("M", "WT", Decimal('1.53')), 1)
        self.assertEqual(score("M", "WT", Decimal('1')), 0)
        self.assertEqual(score("M", "WT", 1), 0)
        self.assertEqual(score("F", "JT", Decimal('41.68')), 700)
        self.assertEqual(score("M", "PV", Decimal('6.16')), 1284)

        self.assertEqual(score("M", "LJ", Decimal('0.5')), 0)
        self.assertEqual(score("M", "100", 45), 0)

        self.assertEqual(score("?", "NA", 42), None)

        self.assertEqual(score("M", "1000", 150), 988)

        # High jump floating point issue raised by Thor, Norway
        self.assertEqual(score("M", "HJ", Decimal('2.03')), 831)



    def test_unit_name(self):
        """Test the unit names for jumps, throws and track events."""
        self.assertEqual(unit_name("100"), "seconds")
        self.assertEqual(unit_name("200H"), "seconds")
        self.assertEqual(unit_name("3000SC"), "seconds")
        self.assertEqual(unit_name("LJ"), "metres")
        self.assertEqual(unit_name("PV"), "metres")
        self.assertEqual(unit_name("SP"), "metres")
        self.assertEqual(unit_name("WT"), "metres")

    def test_wma_adjusted_score(self):
        "Extra bonus for being old, used by WMA"
        self.assertEqual(score("M", "60H", Decimal('10.58')), 437)


        self.assertEqual(score("M", "60H", Decimal('11.25'), 50), 489)
        self.assertEqual(score("M", "LJ", Decimal('4.77'), 50), 556)
        self.assertEqual(score("M", "1000", Decimal('272.91'), 62), 299)

        # Javelin for different ages - reintroduce with some proper jav test data
        # self.assertEqual(score("M", "JT", 30.0), 299) # senior
        # self.assertEqual(score("M", "JT", 30.0, 50), 396) # M50
        # self.assertEqual(score("M", "JT", 30.0, 80), 781)
        # self.assertEqual(score("M", "JT", 30.0, 85), 937)

        
        self.assertEqual(score("M", "SP", Decimal('7.33'), 63), 425)

        self.assertEqual(score("F", "60H", Decimal('10.90'), 53), 777)
        self.assertEqual(score("F", "HJ", Decimal('1.29'), 53), 644)

        # tests from BMAF indoor pentathlon 2023
        self.assertEqual(score("M", "LJ", Decimal('3.57'), 77), 593)
        self.assertEqual(score("M", "LJ", Decimal('5.43'), 35), 508)

        # real one - Amanda Broadhurst at BMAF indoor pentathlon
        # https://data.opentrack.run/en-gb/x/2023/GBR/bmaf-ipen/event/
        self.assertEqual(score("F", "60H", Decimal('12.18'), 40), 485)


        # 2023, someone changed the WMA Hammer factors for some reason.
        # Hammer only done by Masters,  Cheshire Tables has changed too
        # Brian Slaughter's throw from BMAF Throws Pentathlon...
        self.assertEqual(score("M", "HT", Decimal('29.43'), 65), 504)
        self.assertEqual(score("F", "WT", Decimal('13.62'), 65), 824)

        # 2025, EMACS floating point issue, was 486
        # https://data.opentrack.run/en-gb/x/2025/PRT/emacs/event/T18H2/1/1/
        self.assertEqual(score("F", "SP", Decimal('5.61'), 70), 485)



    def test_wma_long_hurdles(self):
        # 300H and 200H replace the 400H for older masters, and score on its table
        self.assertEqual(score("M", "300H", Decimal('45.0'), 60), 896)
        self.assertEqual(score("M", "200H", Decimal('35.0'), 80), 1075)
        self.assertEqual(score("F", "300H", Decimal('65.2'), 50), 391)
        self.assertEqual(score("F", "200H", Decimal('40.0'), 70),
                         score("F", "400H", Decimal('40.0'), 70))

        # each side of the ages where the race changes
        self.assertIsNone(score("M", "300H", Decimal('45.0'), 59))
        self.assertIsNone(score("M", "300H", Decimal('45.0'), 80))
        self.assertIsNone(score("F", "300H", Decimal('45.0'), 49))
        self.assertIsNone(score("F", "300H", Decimal('45.0'), 70))

        # a 200H in its own right still uses the 200H table
        self.assertEqual(score("M", "200H", Decimal('30.0')), 498)
        self.assertNotEqual(score("M", "200H", Decimal('30.0'), 50),
                            score("M", "400H", Decimal('30.0'), 50))

    def test_esaa_adjusted_score(self):
        # Tha famous boys 800 issue.
        self.assertEqual(score("M", "800", 120, esaa=True), 769)

    def test_esaa_girls_600m(self):
        # ESAA Combined Events Score Tables (1st April 2026), girls 600m -
        # previously unscoreable (no F-600 table entry existed).
        self.assertEqual(score("F", "600", Decimal('90.01')), 1013)
        self.assertEqual(score("F", "600", Decimal('110.62')), 626)
        self.assertEqual(score("F", "600", Decimal('177.86')), 1)
        self.assertEqual(score("F", "600", Decimal('180.0')), 0)

    def test_esaa_girls_150m(self):
        # ESAA 2026 tables, girls 150m - previously unscoreable (no F-150 entry).
        self.assertEqual(score("F", "150", Decimal('17.40')), 1048)
        self.assertEqual(score("F", "150", Decimal('20.00')), 735)
        self.assertEqual(score("F", "150", Decimal('25.00')), 277)
        self.assertEqual(score("F", "150", Decimal('30.00')), 28)
        self.assertEqual(score("F", "150", Decimal('31.55')), 1)





if __name__ == '__main__':
    main()
