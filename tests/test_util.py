from app.util.security import new_token


def test_new_token_is_random_and_url_safe():
    first, second = new_token(), new_token()

    assert first != second
    assert len(first) >= 40
    assert all(char.isalnum() or char in "-_" for char in first)
