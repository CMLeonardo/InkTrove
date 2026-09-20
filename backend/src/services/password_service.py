from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    """Gera um hash Argon2id da senha (FR-003). Nunca armazenar a senha em
    texto puro.
    """
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Verifica a senha contra o hash Argon2id armazenado. Retorna False para
    qualquer falha de verificacao (senha incorreta ou hash malformado) - nunca
    propaga detalhes do motivo da falha ao chamador.
    """
    try:
        return _hasher.verify(password_hash, password)
    except VerifyMismatchError:
        return False
    except Exception:
        return False
