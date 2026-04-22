from app.core.security import create_access_token, create_refresh_token, decode_token


def test_access_token_contains_expected_type_and_subject() -> None:
    token = create_access_token("user-123")

    payload = decode_token(token)

    assert payload["sub"] == "user-123"
    assert payload["type"] == "access"
    assert "exp" in payload


def test_refresh_token_contains_expected_type_and_subject() -> None:
    token = create_refresh_token("user-123")

    payload = decode_token(token)

    assert payload["sub"] == "user-123"
    assert payload["type"] == "refresh"
