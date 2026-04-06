from datetime import datetime
from typing import Any, Awaitable, Callable, Dict, Optional

from data.checkin import AthleteCheckinSchema, CheckinSchema, CheckoutSchema
from enums import CheckinTarget, UserRole
from fastapi import HTTPException, status
from repositories.base import DatabaseProtocol
from repositories.checkin_repository import CheckinRepository
from repositories.event_repository import EventRepository
from repositories.subevent_repository import SubeventRepository
from repositories.user_repository import UserRepository

CheckinLookup = Callable[[str, str, datetime], Awaitable[Optional[Dict[str, Any]]]]


class CheckinService:
    def __init__(self, db: DatabaseProtocol) -> None:
        self.repo = CheckinRepository(db)
        self.user_repo = UserRepository(db)
        self.event_repo = EventRepository(db)
        self.subevent_repo = SubeventRepository(db)

    async def list_checkins(self):
        return await self.repo.list_checkins()

    async def create_checkin(self, payload: CheckinSchema):
        doc = self._prepare_checkin_doc(payload)
        doc["user_id"] = await self._resolve_checkin_user_id(doc)
        return await self.repo.insert_checkin(doc)

    async def update_checkin(self, checkin_id: str, updates: CheckoutSchema):
        data = updates.model_dump(exclude_none=True)
        data["updated_at"] = data.get("updated_at") or datetime.utcnow()
        return await self.repo.update_checkin(checkin_id, data)

    async def delete_checkin(self, checkin_id: str):
        return await self.repo.delete_checkin(checkin_id)

    async def check_in_event(self, payload: CheckinSchema):
        doc = self._prepare_checkin_doc(payload)
        doc["user_id"] = await self._resolve_checkin_user_id(doc)
        await self._validate_checkin(doc, CheckinTarget.EVENT)
        return await self._insert_if_new(
            doc,
            self.repo.find_existing_event_checkin,
            doc["event_id"],
            duplicate_message="User is already checked in for this event.",
        )

    async def check_in_subevent(self, payload: CheckinSchema):
        doc = self._prepare_checkin_doc(payload)
        doc["user_id"] = await self._resolve_checkin_user_id(doc)
        await self._validate_checkin(doc, CheckinTarget.SUBEVENT)
        return await self._insert_if_new(
            doc,
            self.repo.find_existing_subevent_checkin,
            doc["subevent_id"],
            duplicate_message="User is already checked in for this subevent.",
        )

    def _prepare_checkin_doc(self, payload: CheckinSchema) -> Dict[str, Any]:
        doc = payload.model_dump()
        doc["checkin_time"] = doc.get("checkin_time") or datetime.utcnow()
        doc["updated_at"] = doc.get("updated_at") or datetime.utcnow()
        return doc

    async def _resolve_checkin_user_id(self, doc: Dict[str, Any]) -> str:
        user_id = doc.get("user_id")
        if user_id:
            user = await self.user_repo.get_user(user_id)
            if user:
                doc.pop("qr_value", None)
                return user_id

        qr_value = doc.get("qr_value") or user_id
        if qr_value:
            user = await self.user_repo.get_user_by_linked_athlete_id(qr_value)
            if user:
                doc.pop("qr_value", None)
                return user["_id"]

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User was not found.",
        )

    async def _validate_checkin(self, doc: Dict[str, Any], target: CheckinTarget):
        await self._ensure_user_exists(doc["user_id"])
        await self._ensure_event_exists(doc["event_id"])

        if target is CheckinTarget.EVENT:
            await self._ensure_event_registration(doc["user_id"], doc["event_id"])
        else:
            await self._ensure_subevent_exists(doc["subevent_id"])
            await self._ensure_main_event_checkin(doc["user_id"], doc["event_id"])
            await self._ensure_subevent_registration(doc["user_id"], doc["subevent_id"])

        await self._ensure_performer_can_check_in(doc["by"])

    async def _ensure_user_exists(self, user_id: str) -> None:
        user = await self.user_repo.get_user(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User was not found.",
            )

    async def _ensure_event_exists(self, event_id: str) -> None:
        event = await self.event_repo.get_event(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event was not found.",
            )

    async def _ensure_subevent_exists(self, subevent_id: str) -> None:
        subevent = await self.subevent_repo.get_subevent(subevent_id)
        if not subevent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Subevent was not found.",
            )

    async def _ensure_event_registration(self, user_id: str, event_id: str) -> None:
        registered = await self.user_repo.is_user_registered_for_event(
            user_id, event_id
        )
        if not registered:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User is not registered for this event.",
            )

    async def _ensure_subevent_registration(
        self, user_id: str, subevent_id: str
    ) -> None:
        registered = await self.user_repo.is_user_registered_for_subevent(
            user_id, subevent_id
        )
        if not registered:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User is not registered for this subevent.",
            )

    async def _ensure_main_event_checkin(self, user_id: str, event_id: str) -> None:
        main_checkin = await self.repo.find_main_event_checkin(user_id, event_id)
        if not main_checkin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User is not checked in to the main event.",
            )

    async def _ensure_performer_can_check_in(self, performer_id: str) -> None:
        allowed_roles = [
            UserRole.EVENT_STAFF.value,
            UserRole.ADMIN.value,
            UserRole.VOLUNTEER.value,
        ]
        performer_allowed = await self.user_repo.user_has_role(
            performer_id, allowed_roles
        )
        if not performer_allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User performing check-in does not have permission.",
            )

    async def _insert_if_new(
        self,
        doc: Dict[str, Any],
        find_existing: CheckinLookup,
        target_id: str,
        duplicate_message: str,
    ):
        existing = await find_existing(
            doc["user_id"],
            target_id,
            doc["checkin_time"],
        )
        if existing:
            return {"created": False, "message": duplicate_message}

        inserted_id = await self.repo.insert_checkin(doc)
        return {
            "created": True,
            "checkin_id": inserted_id,
            "message": "Check-in recorded",
        }

    async def athlete_check_in_event(
        self, payload: AthleteCheckinSchema, idempotency_key: Optional[str] = None
    ):
        """Handle athlete check-in to an event."""
        # Check idempotency key first
        if idempotency_key:
            existing = await self.repo.find_athlete_checkin_by_idempotency_key(
                idempotency_key
            )
            if existing:
                return self._format_athlete_checkin_response(existing, created=False)

        # Validate athlete exists
        athlete = await self.user_repo.get_user(payload.athlete_id)
        if not athlete:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": "ATHLETE_NOT_FOUND", "message": "Athlete not found."},
            )

        # Validate athlete role
        if athlete.get("role") != "athlete":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "code": "NOT_AN_ATHLETE",
                    "message": "User is not an athlete.",
                },
            )

        # Validate bib number matches
        if not await self.user_repo.verify_athlete_bib_match(
            payload.athlete_id, payload.bib_number
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": "BIB_MISMATCH",
                    "message": "Bib number does not match athlete.",
                },
            )

        # Validate event exists
        event = await self.event_repo.get_event(payload.event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": "EVENT_NOT_FOUND", "message": "Event not found."},
            )

        # Validate athlete is registered for event
        if not await self.user_repo.is_user_registered_for_event(
            payload.athlete_id, payload.event_id
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "NOT_REGISTERED",
                    "message": "Athlete is not registered for this event.",
                },
            )

        # Validate person checking in has permission
        await self._ensure_performer_can_check_in(payload.checked_in_by)

        # Check if athlete already checked in
        existing_checkin = await self.repo.find_existing_athlete_event_checkin(
            payload.athlete_id, payload.event_id
        )
        if existing_checkin:
            return self._format_athlete_checkin_response(
                existing_checkin, created=False
            )

        # Create check-in record
        checkin_doc = {
            "athlete_id": payload.athlete_id,
            "bib_number": payload.bib_number,
            "event_id": payload.event_id,
            "subevent_id": None,
            "checkin_time": payload.checkin_time or datetime.utcnow(),
            "checkout_time": payload.checkout_time,
            "method": payload.method,
            "checked_in_by": payload.checked_in_by,
            "created_at": payload.created_at or datetime.utcnow(),
        }

        if idempotency_key:
            checkin_doc["idempotency_key"] = idempotency_key

        checkin_id = await self.repo.insert_checkin(checkin_doc)
        checkin_doc["_id"] = checkin_id

        return self._format_athlete_checkin_response(checkin_doc, created=True)

    async def athlete_check_in_subevent(
        self, payload: AthleteCheckinSchema, idempotency_key: Optional[str] = None
    ):
        """Handle athlete check-in to a subevent."""
        # Check idempotency key first
        if idempotency_key:
            existing = await self.repo.find_athlete_checkin_by_idempotency_key(
                idempotency_key
            )
            if existing:
                return self._format_athlete_checkin_response(existing, created=False)

        # Validate athlete exists
        athlete = await self.user_repo.get_user(payload.athlete_id)
        if not athlete:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": "ATHLETE_NOT_FOUND", "message": "Athlete not found."},
            )

        # Validate athlete role
        if athlete.get("role") != "athlete":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "code": "NOT_AN_ATHLETE",
                    "message": "User is not an athlete.",
                },
            )

        # Validate bib number matches
        if not await self.user_repo.verify_athlete_bib_match(
            payload.athlete_id, payload.bib_number
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": "BIB_MISMATCH",
                    "message": "Bib number does not match athlete.",
                },
            )

        # Validate subevent exists
        subevent = await self.subevent_repo.get_subevent(payload.subevent_id)
        if not subevent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": "SUBEVENT_NOT_FOUND", "message": "Subevent not found."},
            )

        # Get event_id from subevent
        event_id = subevent.get("event_id")
        if not event_id:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"code": "INVALID_SUBEVENT", "message": "Subevent has no parent event."},
            )

        # Validate athlete is registered for subevent
        if not await self.user_repo.is_user_registered_for_subevent(
            payload.athlete_id, payload.subevent_id
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "NOT_REGISTERED",
                    "message": "Athlete is not registered for this subevent.",
                },
            )

        # Check if athlete is checked in to main event
        main_event_checkin = await self.repo.find_existing_athlete_event_checkin(
            payload.athlete_id, event_id
        )
        if not main_event_checkin:
            raise HTTPException(
                status_code=status.HTTP_412_PRECONDITION_FAILED,
                detail={
                    "code": "EVENT_CHECKIN_REQUIRED",
                    "message": f"Athlete must check in to event {event_id} before checking in to subevent {payload.subevent_id}",
                },
            )

        # Validate person checking in has permission
        await self._ensure_performer_can_check_in(payload.checked_in_by)

        # Check if athlete already checked in to subevent
        existing_checkin = await self.repo.find_existing_athlete_subevent_checkin(
            payload.athlete_id, payload.subevent_id
        )
        if existing_checkin:
            return self._format_athlete_checkin_response(
                existing_checkin, created=False
            )

        # Create check-in record
        checkin_doc = {
            "athlete_id": payload.athlete_id,
            "bib_number": payload.bib_number,
            "event_id": event_id,
            "subevent_id": payload.subevent_id,
            "checkin_time": payload.checkin_time or datetime.utcnow(),
            "checkout_time": payload.checkout_time,
            "method": payload.method,
            "checked_in_by": payload.checked_in_by,
            "created_at": payload.created_at or datetime.utcnow(),
        }

        if idempotency_key:
            checkin_doc["idempotency_key"] = idempotency_key

        checkin_id = await self.repo.insert_checkin(checkin_doc)
        checkin_doc["_id"] = checkin_id

        return self._format_athlete_checkin_response(checkin_doc, created=True)

    def _format_athlete_checkin_response(
        self, checkin: Dict[str, Any], created: bool
    ) -> Dict[str, Any]:
        """Format the athlete check-in response."""
        message = (
            f"Athlete check-in {checkin.get('_id')} has been created."
            if created
            else "Athlete already checked in."
        )

        return {
            "message": message,
            "checkin_id": str(checkin.get("_id")),
            "athlete_id": checkin.get("athlete_id"),
            "bib_number": checkin.get("bib_number"),
            "checked_in_at": checkin.get("checkin_time"),
        }
