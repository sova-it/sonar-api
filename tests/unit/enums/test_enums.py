from __future__ import annotations

from enums import CheckinTarget, UserRole


def test_user_role_values_are_strings():
    assert UserRole.ADMIN.value == "admin"
    assert UserRole.GUARDIAN.value == "guardian"
    assert set(role.value for role in UserRole) == {
        "admin",
        "coordinator",
        "event_staff",
        "volunteer",
        "athlete",
        "guardian",
    }


def test_checkin_target_values():
    assert CheckinTarget.EVENT.value == "event"
    assert CheckinTarget.SUBEVENT.value == "subevent"
