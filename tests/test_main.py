"""Tests for the main module."""

import pytest

from myproject.main import hello


def test_hello_default() -> None:
    """Test hello function with default argument."""
    assert hello() == "Hello, World!"


def test_hello_custom_name() -> None:
    """Test hello function with custom name."""
    assert hello("Alice") == "Hello, Alice!"


@pytest.mark.parametrize(
    "name,expected",
    [
        ("Python", "Hello, Python!"),
        ("Poetry", "Hello, Poetry!"),
        ("", "Hello, !"),
    ],
)
def test_hello_parametrized(name: str, expected: str) -> None:
    """Test hello function with various inputs."""
    assert hello(name) == expected

