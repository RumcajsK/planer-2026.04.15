from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class Task(BaseModel):
    id: str
    name: str
    duration_minutes: int = Field(..., gt=0)
    priority: int = Field(..., ge=1, le=5) # 1 - low, 5 - high
    fixed_start: Optional[datetime] = None # If set, this task MUST start at this time
    category: Optional[str] = "General"

class ScheduleRequest(BaseModel):
    tasks: List[Task]
    day_start: datetime
    day_end: datetime
    break_between_tasks: int = 5 # minutes

class ScheduledTask(BaseModel):
    task: Task
    start_time: datetime
    end_time: datetime

class ScheduleResponse(BaseModel):
    scheduled_tasks: List[ScheduledTask]
    unscheduled_tasks: List[Task] # Tasks that couldn't fit
    total_working_time: int
