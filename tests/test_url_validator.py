from url_validator import UrlValidator
import pytest


@pytest.mark.parametrize(
    "url, expected",
    [
        ("https://www.example.com", False),
        ("http://www.caca.com", False),
        ("https://www.youtube.com", True),
        (
            "https://www.udemy.com/course/elegant-automation-frameworks-with-python-and-pytest/learn/lecture/11696830#questions/7104004",
            False,
        ),
        (
            "https://www.udemy.com/course/elegant-automation-frameworks-with-python-and-pytest/learn/lecture/9436500#overview",
            False,
        ),
    ],
)
def test_is_valid_url(url: str, expected: bool) -> None:
    # Test a valid URL
    assert UrlValidator.is_valid_url(url) == expected
