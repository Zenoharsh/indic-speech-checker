from scoring import check_reading, split_words, uses_known_words

LINE = split_words("आज मैंने आलू के पराठे बनाए।")


def test_split_words_drops_punctuation():
    assert LINE == ["आज", "मैंने", "आलू", "के", "पराठे", "बनाए"]
    assert split_words('"वह आई।" – माता-पिता') == ["वह", "आई", "माता-पिता"]


def test_perfect_reading():
    assert all(check_reading(LINE, "आज मैंने आलू के पराठे बनाए।"))


def test_wrong_word_is_the_only_one_marked():
    assert check_reading(LINE, "आज मैंने आलू के पकौड़े बनाए") == [True, True, True, True, False, True]


def test_skipped_word():
    assert check_reading(LINE, "आज मैंने के पराठे बनाए") == [True, True, False, True, True, True]


def test_stopping_early():
    assert check_reading(LINE, "आज मैंने") == [True, True, False, False, False, False]


def test_joined_words_and_spelling_variants_count():
    assert all(check_reading(["पाँच", "बज", "गए"], "पांच बजगए"))


def test_one_wrong_consonant_is_a_mistake():
    assert check_reading(["पानी", "दो"], "पाली दो") == [False, True]


def test_small_vowel_differences_count_as_right():
    assert all(check_reading(["वे", "गए", "माझं"], "वे गये माझे"))


def test_repeating_a_word_is_not_a_mistake():
    assert all(check_reading(LINE, "आज आज मैंने आलू के पराठे बनाए"))


def test_silence():
    assert not any(check_reading(LINE, ""))


def test_generated_sentence_limits_new_words():
    assert uses_known_words("आज आलू बनाए", LINE)
    assert uses_known_words("माँ ने आलू बनाए", LINE + ["ने"])
    assert not uses_known_words("कल बाज़ार गए", LINE)
