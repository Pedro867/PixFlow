"""Geração do Pix Copia e Cola (BR Code estático) e do QR Code correspondente.

Segue o padrão EMV QRCPS-MPM adotado pelo Banco Central (Manual do BR Code).
"""

import base64
import io
import re
import unicodedata
from decimal import Decimal

import segno

_TXID_PATTERN = re.compile(r"[A-Za-z0-9]{1,25}")


def _field(field_id: str, value: str) -> str:
    return f"{field_id}{len(value):02d}{value}"


def _sanitize(text: str, max_length: int) -> str:
    """Remove acentos e deixa em maiúsculas, como o BR Code recomenda."""
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return ascii_text.strip().upper()[:max_length]


def crc16_ccitt(data: str) -> str:
    """CRC16/CCITT-FALSE (polinômio 0x1021, valor inicial 0xFFFF), em hexadecimal."""
    crc = 0xFFFF
    for byte in data.encode():
        crc ^= byte << 8
        for _ in range(8):
            crc = (crc << 1) ^ 0x1021 if crc & 0x8000 else crc << 1
            crc &= 0xFFFF
    return f"{crc:04X}"


def build_pix_copy_paste(
    *,
    pix_key: str,
    merchant_name: str,
    merchant_city: str,
    txid: str,
    amount: Decimal | None = None,
) -> str:
    """Monta o código Pix Copia e Cola estático.

    Sem `amount`, o campo de valor é omitido e o pagador informa o valor no app do banco.
    """
    if not _TXID_PATTERN.fullmatch(txid):
        raise ValueError("txid deve ter de 1 a 25 caracteres alfanuméricos")

    account = _field("00", "br.gov.bcb.pix") + _field("01", pix_key)
    parts = [
        _field("00", "01"),
        _field("01", "11"),  # 11 = QR Code estático
        _field("26", account),
        _field("52", "0000"),
        _field("53", "986"),  # BRL
    ]
    if amount is not None:
        parts.append(_field("54", f"{amount:.2f}"))
    parts += [
        _field("58", "BR"),
        _field("59", _sanitize(merchant_name, 25)),
        _field("60", _sanitize(merchant_city, 15)),
        _field("62", _field("05", txid)),
    ]

    payload = "".join(parts) + "6304"
    return payload + crc16_ccitt(payload)


def qr_code_base64(pix_copy_paste: str) -> str:
    """Imagem PNG do QR Code, codificada em base64 (sem o prefixo `data:`)."""
    buffer = io.BytesIO()
    segno.make(pix_copy_paste, error="m").save(buffer, kind="png", scale=6, border=4)
    return base64.b64encode(buffer.getvalue()).decode()
