"""Decide which words a learner read correctly, from what Saaras heard."""

import re
import unicodedata

READ_WELL = 0.75  # share of a word's letters that must be heard


# Two ways to write the same sound, in each script.
SAME = {
    "\u0901": "\u0902",  # Devanagari chandrabindu and anusvara: पाँच and पांच
    "\u0a81": "\u0a82",  # the same pair in Gujarati
    "\u0a70": "\u0a02",  # Gurmukhi tippi and bindi
    "छः": "छह",  # two spellings of six
    "ये": "ए",  # गये and गए
    "यी": "ई",  # गयी and गई
    "ৎ": "ত্",
    "ళ్ల": "ళ్ళ",  # వెళ్లాలి and వెళ్ళాలి
    # Malayalam letters with no vowel can be one character or two.
    "ൺ": "ണ്",
    "ൻ": "ന്",
    "ർ": "ര്",
    "ൽ": "ല്",
    "ൾ": "ള്",
    "ൿ": "ക്",
}
NUKTAS = "[\u093c\u09bc\u0a3c\u0abc\u0b3c\u0cbc]"  # the dot in ज़, which people often leave out
TAMIL_LINK = "[கசதப]்(?![\u0b80-\u0bff])"  # எனக்குப் and எனக்கு: a joining sound before the next word


def normalise(text):
    """Remove differences that are only spelling, so we judge what was said."""
    text = unicodedata.normalize("NFD", text.lower())
    text = re.sub(NUKTAS, "", text)
    for written, sound in SAME.items():
        text = text.replace(written, sound)
    text = re.sub(TAMIL_LINK, "", text)
    return "".join(c for c in text if unicodedata.category(c)[0] in "LMN")


def split_words(text):
    """Words as they should be shown, without punctuation around them."""
    words = []
    for word in text.split():
        marks = "".join(c for c in word if unicodedata.category(c)[0] in "PS")
        words.append(word.strip(marks))
    return [w for w in words if normalise(w)]


def in_block(word, start):
    """True if every letter belongs to the script whose 128 places begin at start. Digits don't count."""
    letters = re.sub("[\u200c\u200d'’-]", "", word)
    return bool(letters) and all(
        start <= ord(c) < start + 0x80 and unicodedata.category(c)[0] in "LM" for c in letters
    )


def is_vowel(letter):
    """Vowels and vowel signs. Saaras and the learner may spell these differently."""
    # Unicode gives each Indian script 128 places from 0900, with its vowels in the same ones.
    vowel = "\u0900" <= letter < "\u0d80" and 0x04 <= ord(letter) % 0x80 <= 0x14
    return vowel or unicodedata.category(letter)[0] == "M"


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
    """Return one True or False per word. Works even if Saaras joins or splits words.

    Every consonant must be heard, so पानी read as पाली is a mistake.
    """
    letters = [normalise(w) for w in words]
    found = matched_letters("".join(letters), normalise(heard))
    result, start = [], 0
    for word in letters:
        part = found[start : start + len(word)]
        consonants_heard = all(ok or is_vowel(c) for c, ok in zip(word, part))
        result.append(consonants_heard and sum(part) / len(word) >= READ_WELL)
        start += len(word)
    return result


def uses_known_words(sentence, known, allowed_new=1):
    """True if a generated sentence has at most allowed_new words the learner hasn't read."""
    known = {normalise(w) for w in known}
    new = {normalise(w) for w in split_words(sentence)} - known
    return len(new) <= allowed_new
