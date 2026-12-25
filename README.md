# suffix-automaton

A suffix automaton - built entirely from scratch - is the smallest
possible deterministic automaton that recognizes exactly the set of
every substring of a given string, built online (one character at
a time) in O(n) total states and transitions. It answers "is this a
substring" by following transitions character by character, and
counts the number of *distinct* substrings without enumerating them.

## Decisions worth knowing

- **Each state has a `length` and a `link`** (pointing to the state
  for its longest proper suffix in a different equivalence class),
  rather than each state representing one specific substring: a
  state represents a whole *equivalence class* of substrings
  sharing the same ending positions, which is what keeps the
  automaton's size linear even though the number of distinct
  substrings can be quadratic.
- **Extending by one character sometimes clones a state**, splitting
  it in two: adding a character can make a range of suffix lengths
  that used to belong together diverge partway through, and cloning
  is what lets the two resulting groups be treated separately
  without losing any transition or suffix-link information.
- **The suffix-link chain is walked and relinked on every
  extension**, not fixed once at creation: the automaton is built
  online, so every link encodes a relationship for the string *as
  it exists so far* - adding a character changes which substrings
  exist, and the walk-and-patch step is the proven online update
  rule (Blumer et al.) that keeps every invariant intact.

## Usage

```python
from suffix_automaton import SuffixAutomaton

automaton = SuffixAutomaton("banana")
automaton.contains("ana")               # True
automaton.contains("xyz")               # False
automaton.count_distinct_substrings()   # 15
```

## Tests

`pytest` (5 tests) plus an end-to-end demo checking substrings of a
sentence and timing construction on a 36,000-character text.

- `test_matches_brute_force_contains_and_count_across_many_random_strings`
  is the strongest available correctness check: for 100 random
  strings, every one of their own substrings must be reported as
  contained, and the distinct-substring count is cross-checked
  against an independent brute-force enumeration via a set.

## Known limitations

- Built for a single static string at construction time; there's no
  API to append characters after construction (the underlying
  `_extend` method is online internally, but not exposed for
  incremental use).
- No support for suffix-array-style operations (like finding all
  occurrence positions); this focuses on membership testing and
  distinct-substring counting.
