from deps.auth import create_token, decode_token


def test_jwt_roundtrip():
    token = create_token("u1", "CLIENT")
    payload = decode_token(token)
    assert payload["sub"] == "u1"
    assert payload["role"] == "CLIENT"
