"""A suffix automaton - built from scratch - is the smallest
possible deterministic automaton that recognizes exactly the set of
every substring of a given string, built online (one character at a
time) in O(n) total states and transitions. Once built, it answers
"is this a substring" by simply following transitions character by
character, and it can count the number of *distinct* substrings of
the original string without ever enumerating them.

## Why each state tracks a `length` (the length of its longest
represented substring) and a `link` (pointing to the state for its
longest *proper suffix* that is NOT equivalent to it), rather than
each state representing just one specific substring

A single state in a suffix automaton represents an entire
*equivalence class* of substrings - every substring that occurs at
exactly the same set of ending positions in the original string
collapses into one state, which is precisely what keeps the
automaton's total size linear in the string's length rather than
quadratic (the number of distinct substrings themselves can be
O(n^2)). The `link` structure (forming a tree, the "suffix link
tree") is what lets the automaton represent a whole range of
substring lengths - from `length[link[v]] + 1` to `length[v]` - as
belonging to the same state, which is also exactly the information
needed to count distinct substrings without listing them: each
state contributes `length[v] - length[link[v]]` new distinct
substrings, summed over every non-initial state.

## Why extending the automaton by one character sometimes requires
*cloning* an existing state (splitting it into two) rather than
only ever creating new states and new transitions

Adding a new character can make the string "so far" no longer map
cleanly onto the existing equivalence classes: a state that used to
represent one range of suffix lengths may need to represent only
part of that range once a new suffix (ending at the new character)
diverges from it partway through. Cloning preserves every
transition and ending-position-set property of the original state
for the substrings that still belong together, while letting the
new shorter state absorb exactly the lengths that the new character
has caused to diverge - without cloning, the two groups of
substrings that now need different treatment would be forced to
stay incorrectly lumped into one state.

## Why the suffix-link chain is walked and relinked specifically
when extending with a new character, rather than being fixed once
at the automaton's creation and never touched again

The automaton is built *online*, one character at a time, which
means every suffix link, by definition, encodes a relationship
between substrings of the string *as it exists so far* - adding a
character changes which substrings exist, so the suffix links that
described the old string's relationships are not automatically still
correct for the new, longer string. Walking the chain from the
previous "last" state and patching each predecessor's transition (or
determining that a clone is needed) is precisely the online update
rule the suffix automaton's construction algorithm (Blumer et al.)
proves keeps every invariant intact after each character is added.
"""

from __future__ import annotations

__all__ = ["SuffixAutomaton"]


class _State:
    __slots__ = ("length", "link", "transitions")

    def __init__(self, length):
        self.length = length
        self.link = -1
        self.transitions = {}


class SuffixAutomaton:
    """A suffix automaton built online over `text`."""

    def __init__(self, text=""):
        self._states = [_State(0)]
        self._last = 0
        for char in text:
            self._extend(char)

    def _extend(self, char):
        states = self._states
        new_state_index = len(states)
        states.append(_State(states[self._last].length + 1))
        current = self._last

        while current != -1 and char not in states[current].transitions:
            states[current].transitions[char] = new_state_index
            current = states[current].link

        if current == -1:
            states[new_state_index].link = 0
        else:
            target = states[current].transitions[char]
            if states[current].length + 1 == states[target].length:
                states[new_state_index].link = target
            else:
                clone_index = len(states)
                clone = _State(states[current].length + 1)
                clone.transitions = dict(states[target].transitions)
                clone.link = states[target].link
                states.append(clone)

                while current != -1 and states[current].transitions.get(char) == target:
                    states[current].transitions[char] = clone_index
                    current = states[current].link

                states[target].link = clone_index
                states[new_state_index].link = clone_index

        self._last = new_state_index

    def contains(self, pattern):
        """True if `pattern` occurs as a substring of the original text."""
        current = 0
        states = self._states
        for char in pattern:
            if char not in states[current].transitions:
                return False
            current = states[current].transitions[char]
        return True

    def count_distinct_substrings(self):
        """Returns the number of distinct (non-empty) substrings
        of the original text, computed without enumerating them."""
        states = self._states
        total = 0
        for i in range(1, len(states)):
            link = states[i].link
            link_length = states[link].length if link != -1 else 0
            total += states[i].length - link_length
        return total
