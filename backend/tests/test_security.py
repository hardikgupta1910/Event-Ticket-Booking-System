
from app.utils.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)


def test_password_is_hashed():
    password = "StrongPassword123"

    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)


def test_wrong_password_is_rejected():
    hashed = hash_password("StrongPassword123")

    assert not verify_password("WrongPassword123", hashed)


def test_access_token_contains_user_information():
    token = create_access_token(user_id=1, role="user")

    payload = decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == "1"
    assert payload["role"] == "user"


def test_invalid_token_is_rejected():
    payload = decode_access_token("invalid.token.value")

    assert payload is None
