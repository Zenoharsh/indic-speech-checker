"""Decide which words a learner read correctly, from what Saaras heard."""

import unicodedata

READ_WELL = 0.75  # share of a word's letters that must be heard


def normalise(text):
    """Remove differences that are only spelling, so we judge what was said."""
    text = unicodedata.normalize("NFD", text.lower())
    text = text.replace("\u093c", "")  # nukta: ज़ and ज
    text = text.replace("\u0901", "\u0902")  # chandrabindu and anusvara: पाँच and पांच
    text = text.replace("छः", "छह")  # two spellings of six
    return "".join(c for c in text if unicodedata.category(c)[0] in "LMN")


def split_words(text):
    """Words as they should be shown, without punctuation around them."""
    words = []
    for word in text.split():
        marks = "".join(c for c in word if unicodedata.category(c)[0] in "PS")
        words.append(word.strip(marks))
    return [w for w in words if normalise(w)]


def matched_letters(expected, heard):
    """For each letter of expected, was it heard in place? Uses the cheapest alignment."""
    rows, cols = len(expected) + 1, len(heard) + 1
    cost = [[i + j if i * j == 0 else 0 for j in range(cols)] for i in range(rows)]
    for i in range(1, rows):
        for j in range(1, cols):
            swap = cost[i - 1][j - 1] + (expected[i - 1] != heard[j - 1])
            cost[i][j] = min(swap, cost[i - 1][j] + 1, cost[i][j - 1] + 1)
    found = [False] * len(expected)
    i, j = rows - 1, cols - 1
    while i and j:
        same = expected[i - 1] == heard[j - 1]
        if cost[i][j] == cost[i - 1][j - 1] + (not same):
            found[i - 1] = same
            i, j = i - 1, j - 1
        elif cost[i][j] == cost[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
    return found


def check_reading(words, heard):
    """Return one True or False per word. Works even if Saaras joins or splits words."""
    letters = [normalise(w) for w in words]
    found = matched_letters("".join(letters), normalise(heard))
    result, start = [], 0
    for word in letters:
        part = found[start : start + len(word)]
        result.append(sum(part) / len(word) >= READ_WELL)
        start += len(word)
    return result


def uses_known_words(sentence, known, allowed_new=1):
    """True if a generated sentence has at most allowed_new words the learner hasn't read."""
    known = {normalise(w) for w in known}
    new = {normalise(w) for w in split_words(sentence)} - known
    return len(new) <= allowed_new
