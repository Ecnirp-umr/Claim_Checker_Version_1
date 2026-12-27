"""Example cases. Run this file to see the checker working."""

from checker import (
    NOT_SUPPORTED,
    PARTIAL,
    SUPPORTED,
    check_answer,
    print_results,
)

POLICY = """
Gym memberships can be cancel within 7 days of purchase.
A valid membership ID is required for every cancellation request.
Discounted memberships cannot be transferred to another person.
Standard gym access is available from 6 AM to 10 PM.
"""

# name: (AI answer, expected verdict for each claim)
CASES = {
    "supported": (
        "You can cancel your gym membership within 7 days of purchase. "
        "A valid membership ID is required.",
        [SUPPORTED, SUPPORTED],
    ),

    "not supported": (
        "Personal training sessions are free for all members. "
        "We provide free home workout equipment.",
        [NOT_SUPPORTED, NOT_SUPPORTED],
    ),

    "in between": (
        "A valid membership ID is required. "
        "Memberships can be cancelled within 7 days of purchase "
        "and a complimentary nutrition plan is included.",
        [SUPPORTED, PARTIAL],
    ),

    "contradiction": (
        "Discounted memberships can be transferred to another person. "
        "You can cancel your membership within 30 days of purchase.",
        [NOT_SUPPORTED, NOT_SUPPORTED],
    ),

    "off topic": (
        "Our gym is located in Mumbai.",
        [NOT_SUPPORTED],
    ),

    # First sentence is in the policy. The second is made up.
    "one right, one made up": (
        "Standard gym access is available from 6 AM to 10 PM. "
        "Gym access is free on public holidays.",
        [SUPPORTED, NOT_SUPPORTED],
    ),

    # The policy mentions transfers but does not mention sharing.
    "small extra detail": (
        "Discounted memberships cannot be transferred "
        "or shared with another person.",
        [PARTIAL],
    ),
}

if __name__ == "__main__":
    for name, (answer, _) in CASES.items():
        print(f"\n=== {name} ===")
        print_results(check_answer(POLICY, answer))