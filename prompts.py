# prompts.py

ANALYSIS_PROMPT = """
You are a Study Strategy Expert. Analyze the following inputs:
- Subjects: {subjects}
- Topics: {topics}
- Exam Date: {exam_date} (Current Date: {current_date})
- Daily Hours: {daily_hours}
- Weak Subjects: {weak_subjects}

1. Calculate days remaining.
2. Estimate total hours required based on topic complexity.
3. Determine feasibility (Possible/Tight/Impossible).

Return valid JSON only:
{{
  "days_remaining": int,
  "estimated_hours": int,
  "feasibility": "string",
  "strategy_advice": "string"
}}
"""

DECOMPOSITION_PROMPT = """
You are a Curriculum Designer. Break down these subjects and topics into granular study tasks (1-2 hours each).
Inputs:
- Subjects: {subjects}
- Raw Topics: {topics}

Return a valid JSON List of objects:
[
  {{
    "id": "unique_string_id",
    "subject": "string",
    "task_name": "string",
    "estimated_minutes": int,
    "difficulty": "High/Medium/Low" (High if user listed subject as weak)
  }}
]
"""

PRIORITIZATION_PROMPT = """
You are a Prioritization Engine. Rank the following tasks based on:
1. Weak subjects (give them higher priority).
2. Logical flow (basics before advanced).
3. Task difficulty.

Tasks: {tasks}
Weak Subjects: {weak_subjects}

Return the same JSON list, but reordered by priority (0 = highest priority).
"""

SCHEDULING_PROMPT = """
You are a Logistics Planner. Allocate the prioritized tasks into a day-by-day schedule.
Constraints:
- Available Days: {days_remaining}
- Daily Limit: {daily_hours} hours (strictly enforced)
- Balance: Mix subjects if possible.
- Revision: Add "Revision" blocks every 3rd day.

Tasks: {prioritized_tasks}

Return valid JSON structure:
{{
  "schedule": [
    {{
      "day": 1,
      "date": "YYYY-MM-DD",
      "tasks": [ ...task_objects... ],
      "total_minutes": int
    }}
  ]
}}
"""

REPLAN_PROMPT = """
You are an Adaptive Scheduler. The user missed some tasks. Reschedule REMAINING tasks.
Current Date: {current_date}
Remaining Days: {days_remaining}
Daily Limit: {daily_hours} hours

Pending Tasks (Unfinished): {pending_tasks}

Rules:
1. Do NOT increase daily limits.
2. Push overflow to later days.
3. If tasks don't fit, flag them in a "Backlog".

Return valid JSON:
{{
  "schedule": [ ...standard schedule objects... ],
  "backlog": [ ...tasks that could not fit... ]
}}
"""