"""
BeePlan GUI entry point.
Uses PyQt6 to display weekly timetable and conflict reports.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List, TYPE_CHECKING

if TYPE_CHECKING:
    from .models import ScheduleSlot

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QFileDialog,
)

try:
    from .models import Course, Instructor, Room
    from .scheduler import Scheduler
except ImportError:
    # Direct execution fallback
    from models import Course, Instructor, Room
    from scheduler import Scheduler


DATA_PATH = Path(__file__).resolve().parent / "data" / "sample_data.json"


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("BeePlan - Course Scheduler")
        self.setGeometry(100, 100, 1100, 720)

        self.days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
        self.hours = list(range(9, 18))

        self.courses: List[Course] = []
        self.rooms: List[Room] = []
        self.instructors: List[Instructor] = []
        self.scheduler: Scheduler | None = None
        self.last_result = None

        self._load_initial_data()
        self._init_ui()

    # ---------- UI ----------
    def _init_ui(self) -> None:
        central = QWidget()
        layout = QVBoxLayout()

        header = QLabel("Weekly Timetable")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(header)

        self.table = QTableWidget(len(self.hours), len(self.days))
        self.table.setHorizontalHeaderLabels(self.days)
        self.table.setVerticalHeaderLabels([f"{h:02d}:00" for h in self.hours])
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        gen_btn = QPushButton("Generate Schedule")
        gen_btn.clicked.connect(self._on_generate)
        btn_layout.addWidget(gen_btn)

        report_btn = QPushButton("View Report")
        report_btn.clicked.connect(self._on_report)
        btn_layout.addWidget(report_btn)

        load_btn = QPushButton("Load JSON/CSV")
        load_btn.clicked.connect(self._on_load_file)
        btn_layout.addWidget(load_btn)

        layout.addLayout(btn_layout)
        central.setLayout(layout)
        self.setCentralWidget(central)
        self._render_schedule([])

    # ---------- Data loading ----------
    def _load_initial_data(self) -> None:
        if DATA_PATH.exists():
            self._load_from_json(DATA_PATH)

    def _load_from_json(self, path: Path) -> None:
        # HATA 1: Exception handling eksik - dosya okuma hatası yakalanmıyor
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        # HATA 2: Validation eksik - data None olabilir veya key'ler eksik olabilir
        self.instructors = [Instructor(**ins) for ins in data.get("instructors", [])]
        self.rooms = [Room(**room) for room in data.get("rooms", [])]
        self.courses = [Course(**course) for course in data.get("courses", [])]
        self.scheduler = Scheduler(self.courses, self.rooms, self.instructors)

    # ---------- Actions ----------
    def _on_generate(self) -> None:
        if not self.scheduler:
            QMessageBox.warning(self, "No data", "Please load data first.")
            return
        # HATA 12: Exception handling eksik - generate() exception fırlatabilir
        result = self.scheduler.generate()
        self.last_result = result
        # HATA 13: None check eksik - result veya result.slots None olabilir
        if result.success:
            self._render_schedule(result.slots)
            QMessageBox.information(self, "Success", "Schedule generated without conflicts.")
        else:
            self._render_schedule(result.slots)
            QMessageBox.warning(self, "Incomplete", "Could not place all courses. See report.")

    def _on_report(self) -> None:
        if not self.last_result:
            QMessageBox.information(self, "Report", "No schedule generated yet.")
            return
        text = "\n".join(self.last_result.violations) if self.last_result.violations else "No violations."
        QMessageBox.information(self, "Validation Report", text)

    def _on_load_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Load data file",
            str(DATA_PATH.parent),
            "Data Files (*.json *.csv)",
        )
        if not path:
            return
        if path.endswith(".json"):
            self._load_from_json(Path(path))
            QMessageBox.information(self, "Loaded", f"Loaded data from {path}")
        else:
            QMessageBox.warning(self, "Not implemented", "CSV loading is not implemented yet.")

    # ---------- Rendering ----------
    def _render_schedule(self, slots: List["ScheduleSlot"]) -> None:
        self.table.clearContents()
        for r in range(len(self.hours)):
            for c in range(len(self.days)):
                self.table.setItem(r, c, QTableWidgetItem(""))
        color_map: Dict[int, QColor] = {}
        for slot in slots:
            # HATA 3: Index out of range riski - slot.hour veya slot.day geçersiz olabilir
            # HATA 4: None check eksik - slot, slot.course, slot.room None olabilir
            row = self.hours.index(slot.hour)  # ValueError if slot.hour not in self.hours
            col = self.days.index(slot.day)    # ValueError if slot.day not in self.days
            item = QTableWidgetItem(f"{slot.course.code}\n{slot.room.id}")  # AttributeError if None
            color = color_map.get(slot.course.instructor_id)
            if not color:
                color = QColor.fromHsv((slot.course.instructor_id * 70) % 360, 160, 240)
                color_map[slot.course.instructor_id] = color
            item.setBackground(color)
            item.setFlags(item.flags() ^ Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(row, col, item)


def main() -> None:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()


