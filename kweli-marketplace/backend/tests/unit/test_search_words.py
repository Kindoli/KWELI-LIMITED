import pytest

from app.modules.search.words import understand


@pytest.mark.parametrize(
    ("typed", "text", "kinds"),
    [
        ("Kira", ["kira"], set()),
        ("Land for sale in Kira", ["kira"], {"land"}),
        ("houses near the lake", ["lake"], {"home"}),
        ("land and houses", [], {"land", "home"}),
        ("property in Uganda", [], set()),
        ("50x100 & | ! :* ' plot", ["50x100", "plot"], set()),
    ],
)
def test_words_that_matter(typed: str, text: list[str], kinds: set[str]) -> None:
    words = understand(typed)
    assert words.text == text
    assert words.kinds == kinds


def test_long_texts_are_shortened() -> None:
    assert len(understand("plot " * 40).text) == 10
