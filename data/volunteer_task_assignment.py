from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class VolunteerTaskAssignmentSchema(BaseModel):
    volunteer_id: str
    task_id: str
    assigned_by: Optional[str] = None
    assigned_at: Optional[datetime] = None
    Shift_Start_Date_Time: Optional[datetime] = None
    Volunteer_Shift: Optional[str] = None
    is_confirmed: Optional[bool] = False


class VolunteerTaskAssignmentUpdateSchema(BaseModel):
    volunteer_id: Optional[str] = None
    task_id: Optional[str] = None
    assigned_by: Optional[str] = None
    assigned_at: Optional[datetime] = None
    Shift_Start_Date_Time: Optional[datetime] = None
    Volunteer_Shift: Optional[str] = None
    is_confirmed: Optional[bool] = None
