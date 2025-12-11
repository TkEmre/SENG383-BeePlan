"""
Core data models for the BeePlan scheduler.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Instructor:
    id: int
    name: str
    availability: Dict[str, List[int]] = field(default_factory=dict)
    daily_hours: Dict[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        # Default availability: all hours are available if not provided.
        if not self.availability:
            self.availability = {day: list(range(9, 18)) for day in ["Mon", "Tue", "Wed", "Thu", "Fri"]}
        # Track assigned theory hours per day.
        self.daily_hours = {day: 0 for day in ["Mon", "Tue", "Wed", "Thu", "Fri"]}


@dataclass
class Room:
    id: str
    capacity: int
    is_lab: bool


@dataclass
class Course:
    code: str
    name: str
    instructor_id: int
    duration: int  # in hours
    is_lab: bool
    students_count: int
    year: int  # 1,2,3,4
    is_elective: bool = False
    department: Optional[str] = None  # e.g., "CENG" or "SENG"
    related_theory_course: Optional[str] = None  # if lab, the code of the theory course


@dataclass
class ScheduleSlot:
    day: str
    hour: int  # 9 means 09:00
    course: Course
    room: Room


