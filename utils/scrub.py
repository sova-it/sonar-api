# Fields visible only to admins
_ADMIN_ONLY = {"password_hash"}

# Fields visible to admins and coordinators (raw user doc field names)
_COORDINATOR_AND_ABOVE = {"email", "phone", "dob", "medical_info", "emergency_contact_name", "emergency_contact_phone"}

# Same fields in the projected participant shape (camelCase)
_COORDINATOR_AND_ABOVE_PARTICIPANT = {"email", "phone"}

_PRIVILEGED_ROLES = {"admin", "coordinator", "volunteer"}


def scrub_user(user: dict, requester_role: str) -> dict:
    """Remove sensitive fields from a raw user document based on the requester's role."""
    result = {k: v for k, v in user.items() if k not in _ADMIN_ONLY}

    if requester_role not in _PRIVILEGED_ROLES:
        result = {k: v for k, v in result.items() if k not in _COORDINATOR_AND_ABOVE}

    return result


def scrub_participant(participant: dict, requester_role: str) -> dict:
    """Remove sensitive fields from a participant dict (camelCase projected shape)."""
    if requester_role in _PRIVILEGED_ROLES:
        return participant
    return {k: v for k, v in participant.items() if k not in _COORDINATOR_AND_ABOVE_PARTICIPANT}
