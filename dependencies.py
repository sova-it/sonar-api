# app/dependencies.py
from config.database import database
from fastapi import Depends
from services.auth_service import AuthService
from services.checkin_service import CheckinService
from services.event_service import EventService
from services.notification_service import NotificationService
from services.score_service import ScoreService
from services.subevent_service import SubeventService
from services.support_message_service import SupportMessageService
from services.user_service import UserService
from services.volunteer_task_assignment_service import (
    VolunteerTaskAssignmentService,
)
from services.volunteer_task_service import VolunteerTaskService


async def get_db():
    return database


def get_user_service(db=Depends(get_db)):
    return UserService(db)


def get_event_service(db=Depends(get_db)):
    return EventService(db)


def get_subevent_service(db=Depends(get_db)):
    return SubeventService(db)


def get_score_service(db=Depends(get_db)):
    return ScoreService(db)


def get_volunteer_task_service(db=Depends(get_db)):
    return VolunteerTaskService(db)


def get_volunteer_task_assignment_service(db=Depends(get_db)):
    return VolunteerTaskAssignmentService(db)


def get_checkin_service(db=Depends(get_db)):
    return CheckinService(db)


def get_support_message_service(db=Depends(get_db)):
    return SupportMessageService(db)


def get_notification_service(db=Depends(get_db)):
    return NotificationService(db)


def get_auth_service(db=Depends(get_db)):
    return AuthService(db)
