from src.services.password_service import hash_password, verify_password


def test_hash_password_produces_different_output_each_time() -> None:
    password = "Senha-Forte-123"
    assert hash_password(password) != hash_password(password)


def test_hash_password_never_returns_plaintext() -> None:
    password = "Senha-Forte-123"
    assert password not in hash_password(password)


def test_verify_password_accepts_correct_password() -> None:
    password = "Senha-Forte-123"
    assert verify_password(password, hash_password(password)) is True


def test_verify_password_rejects_incorrect_password() -> None:
    assert verify_password("senha-errada", hash_password("Senha-Forte-123")) is False


def test_verify_password_rejects_malformed_hash() -> None:
    assert verify_password("qualquer-coisa", "hash-invalido") is False
