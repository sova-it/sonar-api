from data.auth import QRLoginSchema


def test_qr_login_schema_accepts_qr_value_field():
    payload = QRLoginSchema.model_validate({"qr_value": "SOVA-123"})

    assert payload.qr_value == "SOVA-123"


def test_qr_login_schema_accepts_linked_athlete_id_field():
    payload = QRLoginSchema.model_validate({"linked_athlete_id": "SOVA-123"})

    assert payload.qr_value == "SOVA-123"