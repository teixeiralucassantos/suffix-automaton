import random

from suffix_automaton import SuffixAutomaton


def _brute_force_distinct_substrings(text):
    substrings = set()
    n = len(text)
    for i in range(n):
        for j in range(i + 1, n + 1):
            substrings.add(text[i:j])
    return len(substrings)


def _all_substrings(text):
    n = len(text)
    return {text[i:j] for i in range(n) for j in range(i + 1, n + 1)}


class TestSuffixAutomaton:
    def test_contains_every_substring_of_banana(self):
        automaton = SuffixAutomaton("banana")
        for s in _all_substrings("banana"):
            assert automaton.contains(s), s
        assert not automaton.contains("xyz")
        assert not automaton.contains("nnn")

    def test_distinct_substring_count_for_known_examples(self):
        # "aaaa" has distinct substrings: a, aa, aaa, aaaa = 4
        assert SuffixAutomaton("aaaa").count_distinct_substrings() == 4
        # "abcdefg" (all distinct chars): every substring is unique,
        # count = n*(n+1)/2 = 7*8/2 = 28
        assert SuffixAutomaton("abcdefg").count_distinct_substrings() == 28

    def test_empty_string_has_no_substrings(self):
        automaton = SuffixAutomaton("")
        assert automaton.count_distinct_substrings() == 0
        assert automaton.contains("") is True  # the empty pattern trivially matches

    def test_matches_brute_force_contains_and_count_across_many_random_strings(self):
        """The strongest available correctness check: for each of
        100 random strings over small alphabets, every one of its
        own substrings must be reported as contained, and the
        distinct-substring count must match an independent
        brute-force enumeration via a set."""
        random.seed(8)
        for alphabet, trials in [("ab", 60), ("abc", 40)]:
            for _ in range(trials):
                length = random.randint(1, 18)
                text = "".join(random.choice(alphabet) for _ in range(length))
                automaton = SuffixAutomaton(text)

                for s in _all_substrings(text):
                    assert automaton.contains(s), (text, s)

                expected_count = _brute_force_distinct_substrings(text)
                assert automaton.count_distinct_substrings() == expected_count, text

    def test_a_string_not_present_is_correctly_rejected(self):
        automaton = SuffixAutomaton("mississippi")
        assert automaton.contains("issi")
        assert automaton.contains("ppi")
        assert not automaton.contains("xyz")
        assert not automaton.contains("mississippian")
