from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    COORDINATOR = "coordinator"
    EVENT_STAFF = "event_staff"
    VOLUNTEER = "volunteer"
    ATHLETE = "athlete"
    GUARDIAN = "guardian"
