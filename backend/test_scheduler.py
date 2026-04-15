import sys
import os
from datetime import datetime, timedelta

# Add the backend to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.schemas import Task, ScheduleRequest
from app.scheduler import calculate_schedule

def test_simple_scheduling():
    day_start = datetime(2026, 4, 15, 8, 0) # 8:00 AM
    day_end = datetime(2026, 4, 15, 20, 0)  # 8:00 PM
    
    tasks = [
        Task(id="1", name="Meeting", duration_minutes=60, priority=5, fixed_start=datetime(2026, 4, 15, 10, 0)),
        Task(id="2", name="Deep Work", duration_minutes=120, priority=4),
        Task(id="3", name="Email", duration_minutes=30, priority=2),
    ]
    
    request = ScheduleRequest(
        tasks=tasks,
        day_start=day_start,
        day_end=day_end,
        break_between_tasks=10
    )
    
    response = calculate_schedule(request)
    
    print(f"Total Working Time: {response.total_working_time} min")
    for st in response.scheduled_tasks:
        print(f"{st.start_time.strftime('%H:%M')} - {st.end_time.strftime('%H:%M')}: {st.task.name}")
    
    for un in response.unscheduled_tasks:
        print(f"COULD NOT SCHEDULE: {un.name}")

if __name__ == "__main__":
    test_simple_scheduling()
