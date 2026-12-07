"""Testes unitarios de normalizacao usada na deteccao de duplicidade
(FR-023, research.md item 2): nome/e-mail via lower(trim(...)); telefone e
WhatsApp comparados apenas pelos digitos, ignorando formatacao.
"""

from src.services.client_service import _normalize_digits, _normalize_text


def test_normalize_text_lowercases_and_trims() -> None:
    assert _normalize_text("  Ana Souza  ") == "ana souza"


def test_normalize_text_returns_none_for_none_or_blank() -> None:
    assert _normalize_text(None) is None
    assert _normalize_text("   ") is None


def test_normalize_digits_strips_formatting() -> None:
    assert _normalize_digits("+55 (11) 91234-5678") == "5511912345678"


def test_normalize_digits_returns_none_for_none_or_blank() -> None:
    assert _normalize_digits(None) is None
    assert _normalize_digits("   ") is None
