"""Tests for the checker."""

import unittest

from checker import NOT_SUPPORTED, PARTIAL, SUPPORTED, check_answer
from examples import CASES, POLICY


def verdicts(answer):
    """Return only the verdicts for an answer."""
    return [result.verdict for result in check_answer(POLICY, answer)]


class TestChecker(unittest.TestCase):

    def test_example_cases(self):
        """Every example gives the expected verdicts."""
        for name, (answer, expected) in CASES.items():
            with self.subTest(name=name):
                self.assertEqual(verdicts(answer), expected)

    def test_one_changed_word_is_not_fully_supported(self):
        """'activation' instead of 'purchase' must not pass."""
        answer = (
            "Gym memberships can be cancelled within "
            "7 days of activation."
        )
        self.assertEqual(verdicts(answer), [PARTIAL])

    def test_known_mistakes(self):
        """Record wrong verdicts that we know about."""

        # Correct in meaning, but uses different words.
        self.assertEqual(
            verdicts("You can quit during the first week of joining."),
            [NOT_SUPPORTED],
        )

        # Wrong in meaning, but uses the same words.
        self.assertEqual(
            verdicts("A cancellation is required for every membership ID."),
            [SUPPORTED],
        )


if __name__ == "__main__":
    unittest.main()