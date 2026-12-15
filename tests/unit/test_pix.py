import base64
from decimal import Decimal

import pytest

from app.domain.pix import build_pix_copy_paste, crc16_ccitt, qr_code_base64

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def parse_tlv(payload: str) -> dict[str, str]:
    fields, i = {}, 0
    while i < len(payload):
        field_id, size = payload[i : i + 2], int(payload[i + 2 : i + 4])
        fields[field_id] = payload[i + 4 : i + 4 + size]
        i += 4 + size
    return fields


def build(**overrides) -> str:
    params = {
        "pix_key": "pixflow@example.com",
        "merchant_name": "Pixflow",
        "merchant_city": "São Paulo",
        "txid": "abc123",
    }
    return build_pix_copy_paste(**{**params, **overrides})


def test_crc16_standard_check_value():
    assert crc16_ccitt("123456789") == "29B1"


def test_crc16_matches_bacen_manual_example():
    payload = (
        "00020126580014br.gov.bcb.pix0136123e4567-e12b-12d1-a456-426655440000"
        "5204000053039865802BR5913Fulano de Tal6008BRASILIA62070503***6304"
    )
    assert crc16_ccitt(payload) == "1D3D"


def test_payload_is_well_formed_and_crc_is_valid():
    code = build(amount=Decimal("149.90"))
    assert code[-8:-4] == "6304"
    assert crc16_ccitt(code[:-4]) == code[-4:]

    fields = parse_tlv(code)
    assert fields["01"] == "11"
    assert fields["53"] == "986"
    assert fields["54"] == "149.90"
    assert fields["58"] == "BR"
    assert fields["59"] == "PIXFLOW"
    assert fields["60"] == "SAO PAULO"
    assert parse_tlv(fields["26"]) == {
        "00": "br.gov.bcb.pix",
        "01": "pixflow@example.com",
    }
    assert parse_tlv(fields["62"]) == {"05": "abc123"}


def test_amount_is_omitted_when_not_defined():
    assert "54" not in parse_tlv(build())


def test_amount_always_has_two_decimals():
    assert parse_tlv(build(amount=Decimal(10)))["54"] == "10.00"


def test_merchant_fields_are_truncated():
    fields = parse_tlv(build(merchant_name="N" * 40, merchant_city="C" * 30))
    assert len(fields["59"]) == 25
    assert len(fields["60"]) == 15


@pytest.mark.parametrize("txid", ["", "a" * 26, "com espaço", "acentuação"])
def test_invalid_txid_is_rejected(txid):
    with pytest.raises(ValueError):
        build(txid=txid)


def test_qr_code_is_a_valid_png():
    image = base64.b64decode(qr_code_base64(build(amount=Decimal("1.00"))))
    assert image.startswith(PNG_SIGNATURE)
