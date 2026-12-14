
import pytest

from devbridge.server import validate_name, validate_limit


def test_validate_name_accepts_valid_names():
    assert validate_name("soniyakuchekar71", "owner") == "soniyakuchekar71"
    assert validate_name("DevBridge", "repository") == "DevBridge"


def test_validate_name_rejects_invalid_names():
    with pytest.raises(ValueError):
        validate_name("invalid/name", "owner")


def test_validate_limit_accepts_valid_limits():
    assert validate_limit(1) == 1
    assert validate_limit(50) == 50
    assert validate_limit(100) == 100


def test_validate_limit_rejects_invalid_limits():
    with pytest.raises(ValueError):
        validate_limit(0)

    with pytest.raises(ValueError):
        validate_limit(101)
