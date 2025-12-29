"""
Scheduling engine for BeePlan.
Implements a backtracking search with domain filtering to satisfy
department constraints (instructor availability, exam block, capacity, etc.).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

try:
    from .models import Course, Instructor, Room, ScheduleSlot
except ImportError:
    # Direct execution fallback
    from models import Course, Instructor, Room, ScheduleSlot


@dataclass
class ScheduleResult:
    slots: List[ScheduleSlot]
    violations: List[str] = field(default_factory=list)
    success: bool = False


class Scheduler:
    def __init__(self, courses: List[Course], rooms: List[Room], instructors: List[Instructor]):
        self.courses = courses
        self.rooms = rooms
        self.instructors = instructors
        self.days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
        self.hours = list(range(9, 18))  # 09:00-17:00
        self.exam_block = ("Fri", {13, 14})  # closed hours

    def generate(self) -> ScheduleResult:
        # reset instructor daily hours tracking for a fresh run
        for ins in self.instructors:
            ins.daily_hours = {day: 0 for day in self.days}
        ordered_courses = sorted(self.courses, key=self._course_priority, reverse=True)
        result = ScheduleResult(slots=[])
        success = self._backtrack(ordered_courses, 0, [], result)
        result.success = success
        return result

    # ---------- Backtracking core ----------
    def _backtrack(
        self,
        courses: List[Course],
        idx: int,
        current: List[ScheduleSlot],
        result: ScheduleResult,
    ) -> bool:
        if idx >= len(courses):
            result.slots = list(current)
            return True

        course = courses[idx]
        candidates = self._build_candidates(course, current)
        for day, start_hour, room in candidates:
            slots_for_course = [ScheduleSlot(day, h, course, room) for h in range(start_hour, start_hour + course.duration)]
            if self._all_slots_valid(slots_for_course, current, result):
                # apply
                current.extend(slots_for_course)
                self._apply_instructor_hours(course, day, delta=course.duration)
                if self._backtrack(courses, idx + 1, current, result):
                    return True
                # undo
                self._apply_instructor_hours(course, day, delta=-course.duration)
                for _ in slots_for_course:
                    current.pop()
        result.violations.append(f"Could not place course {course.code}")
        return False

    def _build_candidates(self, course: Course, current: List[ScheduleSlot]) -> List[Tuple[str, int, Room]]:
        # HATA 9: Logic hatası - Room filtresi yanlış: "or not course.is_lab" her zaman True döner
        # Bu yüzden lab dersleri için de normal odalar seçilebilir
        candidate_rooms = [r for r in self.rooms if r.is_lab == course.is_lab or not course.is_lab]
        candidates: List[Tuple[str, int, Room]] = []
        
        # Count current load per day and hour
        day_load = {day: 0 for day in self.days}
        hour_load = {hour: 0 for hour in self.hours}
        for slot in current:
            # HATA 10: None check eksik - slot None olabilir
            day_load[slot.day] += 1
            hour_load[slot.hour] += 1
        
        for day in self.days:
            for hour in self.hours:
                # HATA 11: Boundary check eksik - course.duration 0 veya negatif olabilir
                if hour + course.duration > 18:
                    continue
                for room in candidate_rooms:
                    # Calculate load score (lower is better - less occupied)
                    load_score = day_load[day] + sum(hour_load.get(h, 0) for h in range(hour, hour + course.duration))
                    candidates.append((day, hour, room, load_score))
        
        # Sort by load score (prefer less loaded times), then by day/hour for consistency
        candidates.sort(key=lambda x: (x[3], self.days.index(x[0]), x[1]))
        # Remove load_score from tuples
        return [(day, hour, room) for day, hour, room, _ in candidates]

    def _all_slots_valid(
        self,
        new_slots: List[ScheduleSlot],
        current: List[ScheduleSlot],
        result: ScheduleResult,
    ) -> bool:
        for slot in new_slots:
            ok, reason = self._check_constraints(slot, current)
            if not ok:
                return False
        # Additional ordering: labs after theory if applicable.
        course = new_slots[0].course
        if course.is_lab and course.related_theory_course:
            if not self._lab_after_theory(course.related_theory_course, new_slots, current):
                result.violations.append(f"Lab {course.code} must follow theory {course.related_theory_course}")
                return False
        # Elective rules for 3rd year and department overlap
        if not self._elective_rules_ok(new_slots, current):
            return False
        return True

    def _check_constraints(self, slot: ScheduleSlot, existing: List[ScheduleSlot]) -> Tuple[bool, str]:
        # HATA 5: None check eksik - slot, slot.course, slot.room None olabilir
        course = slot.course
        day = slot.day
        hour = slot.hour
        room = slot.room

        # Friday exam block 13:20-15:10 simplified to 13:00-14:00 slots
        if day == self.exam_block[0] and hour in self.exam_block[1]:
            return False, "Exam block"

        # Room capacity and lab capacity rule
        # HATA 6: Validation eksik - capacity ve students_count negatif olabilir
        if room.capacity < course.students_count:
            return False, "Room capacity exceeded"
        if course.is_lab and course.students_count > 40:
            return False, "Lab capacity > 40"

        # Room availability
        for s in existing:
            if s.day == day and s.hour == hour and s.room.id == room.id:
                return False, "Room conflict"

        # Instructor conflicts and availability
        instructor = self._get_instructor(course.instructor_id)
        if instructor:
            if hour not in instructor.availability.get(day, []):
                return False, "Instructor unavailable"
            for s in existing:
                if s.day == day and s.hour == hour and s.course.instructor_id == instructor.id:
                    return False, "Instructor conflict"
            if not course.is_lab and instructor.daily_hours.get(day, 0) + course.duration > 4:
                return False, "Instructor max daily theory hours exceeded"

        # HATA 7: Logic hatası - Bu kontrol yukarıdaki "Timeslot already occupied" ile duplicate
        # Aynı şeyi iki kere kontrol ediyoruz, gereksiz performans kaybı
        # Avoid any two courses sharing the same day/hour, regardless of room or year
        for s in existing:
            if s.day == day and s.hour == hour:
                return False, "Timeslot already occupied"

        # HATA 8: Logic hatası - Bu kontrol yukarıdaki ile çakışıyor
        # Eğer yukarıdaki kontrol geçerse, bu kontrol asla çalışmaz çünkü aynı koşulu kontrol ediyor
        # Year-level: avoid clashes for same year
        for s in existing:
            if s.day == day and s.hour == hour and s.course.year == course.year:
                return False, "Year overlap"

        return True, "OK"

    def _lab_after_theory(self, theory_code: str, lab_slots: List[ScheduleSlot], existing: List[ScheduleSlot]) -> bool:
        theory_slots = [s for s in existing if s.course.code == theory_code]
        if not theory_slots:
            return False  # cannot place lab before theory exists
        earliest_lab = (lab_slots[0].day, lab_slots[0].hour)
        for slot in theory_slots:
            if self._is_before((slot.day, slot.hour), earliest_lab):
                return True
        return False

    def _elective_rules_ok(self, new_slots: List[ScheduleSlot], existing: List[ScheduleSlot]) -> bool:
        for slot in new_slots:
            course = slot.course
            for s in existing:
                if s.day == slot.day and s.hour == slot.hour:
                    # 3rd year should not overlap with electives
                    if (course.year == 3 and s.course.is_elective) or (s.course.year == 3 and course.is_elective):
                        return False
                    # CENG and SENG electives must not overlap
                    if course.is_elective and s.course.is_elective:
                        if course.department and s.course.department and course.department != s.course.department:
                            return False
        return True

    def _apply_instructor_hours(self, course: Course, day: str, delta: int) -> None:
        instructor = self._get_instructor(course.instructor_id)
        if instructor and not course.is_lab:
            instructor.daily_hours[day] = instructor.daily_hours.get(day, 0) + delta

    def _get_instructor(self, instructor_id: int) -> Optional[Instructor]:
        return next((i for i in self.instructors if i.id == instructor_id), None)

    def _course_priority(self, course: Course) -> int:
        # Higher priority: theory before labs to satisfy ordering, higher duration, higher year, electives last.
        base = 0
        base += course.duration
        base += course.year
        if course.is_lab:
            base -= 1
        if course.is_elective:
            base -= 1
        return base

    @staticmethod
    def _is_before(a: Tuple[str, int], b: Tuple[str, int]) -> bool:
        day_order = {"Mon": 0, "Tue": 1, "Wed": 2, "Thu": 3, "Fri": 4}
        if day_order[a[0]] < day_order[b[0]]:
            return True
        if day_order[a[0]] == day_order[b[0]] and a[1] < b[1]:
            return True
        return False


