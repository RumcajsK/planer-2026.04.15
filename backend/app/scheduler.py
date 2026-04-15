from datetime import datetime, timedelta
from typing import List, Tuple
from .schemas import Task, ScheduledTask, ScheduleRequest, ScheduleResponse

def calculate_schedule(request: ScheduleRequest) -> ScheduleResponse:
    # 1. Separate fixed and flexible tasks
    fixed_tasks = sorted([t for t in request.tasks if t.fixed_start], key=lambda x: x.fixed_start)
    flexible_tasks = sorted([t for t in request.tasks if not t.fixed_start], key=lambda x: (-x.priority, x.duration_minutes))

    scheduled: List[ScheduledTask] = []
    unscheduled: List[Task] = []
    
    # Busy time blocks: (start, end)
    busy_blocks: List[Tuple[datetime, datetime]] = []

    # 2. Place fixed tasks first
    for ft in fixed_tasks:
        start = ft.fixed_start
        end = start + timedelta(minutes=ft.duration_minutes)
        
        # Check for overlap with existing busy blocks
        overlap = False
        for b_start, b_end in busy_blocks:
            if not (end <= b_start or start >= b_end):
                overlap = True
                break
        
        if overlap or start < request.day_start or end > request.day_end:
            unscheduled.append(ft)
        else:
            scheduled.append(ScheduledTask(task=ft, start_time=start, end_time=end))
            busy_blocks.append((start, end))

    # Sort busy blocks for gap finding
    busy_blocks.sort()

    # 3. Place flexible tasks
    for task in flexible_tasks:
        placed = False
        # Calculate possible start times
        # Start looking from day_start
        current_time = request.day_start
        
        # We need a slot of task.duration_minutes
        while current_time + timedelta(minutes=task.duration_minutes) <= request.day_end:
            potential_start = current_time
            potential_end = potential_start + timedelta(minutes=task.duration_minutes)
            
            # Check if this potential slot overlaps with any busy block
            conflict = False
            for b_start, b_end in busy_blocks:
                # Buffer check: ensure there is break_between_tasks if there's a task before/after
                # For simplicity, we just ensure no overlap. 
                # Fine-tuning: add break
                if not (potential_end <= b_start or potential_start >= b_end):
                    conflict = True
                    # Move current_time to after the conflicting block
                    current_time = b_end + timedelta(minutes=request.break_between_tasks)
                    break
            
            if not conflict:
                # Success!
                scheduled.append(ScheduledTask(task=task, start_time=potential_start, end_time=potential_end))
                busy_blocks.append((potential_start, potential_end))
                busy_blocks.sort()
                placed = True
                break
            
            if not conflict:
                # This part is redundant but kept for logic clarity
                break
        
        if not placed:
            unscheduled.append(task)

    # Final polish: sort by start time
    scheduled.sort(key=lambda x: x.start_time)
    
    total_working_time = sum(t.task.duration_minutes for t in scheduled)

    return ScheduleResponse(
        scheduled_tasks=scheduled,
        unscheduled_tasks=unscheduled,
        total_working_time=total_working_time
    )
