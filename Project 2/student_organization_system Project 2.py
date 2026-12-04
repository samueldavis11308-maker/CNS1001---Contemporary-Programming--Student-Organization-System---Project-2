
import json
import math
import os
import shutil
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGIN_FILE = os.path.join(BASE_DIR, "login.txt")
DATA_FILE = os.path.join(BASE_DIR, "student_data.json")
EXAMS_FILE = os.path.join(BASE_DIR, "exams.json")

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"]
EXAM_TYPES = ("Test", "Exam")
EXAM_STATUS_ORDER = ("Today", "Upcoming", "Missed", "Completed")
ASSIGNMENT_STATUS_ORDER = ("Not Started", "In Progress", "Completed", "Overdue")

timetable = []
assignments = []


class Cancelled(Exception):
    """Raised when the user types 'cancel' at a test/exam prompt."""

def submenu(title, options, header=None):
    """Show a numbered menu until the user picks 0 (Back).

    options is a list of (label, function). Invalid input just asks again.
    """
    while True:
        print(f"\n===== {title.upper()} =====")
        if header:
            header()
        for index, (label, _) in enumerate(options, 1):
            print(f"  {index}. {label}")
        print("  0. Back")
        try:
            raw = input("\nChoose an option: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if raw == "0":
            return
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            try:
                options[int(raw) - 1][1]()
            except Cancelled:
                print("  Cancelled - nothing was changed.")
            except (EOFError, KeyboardInterrupt):
                print()
                return
        else:
            print("  Invalid option, please try again.")


def parse_date(value):
    """Return a date, or None if the text can't be read."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value).strip()
    try:
        return date.fromisoformat(text)
    except ValueError:
        pass
    for pattern in ("%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%d %b %Y", "%d %B %Y"):
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            pass
    return None


def parse_time(value):
    if not value:
        return None
    text = str(value).strip()
    for pattern in ("%H:%M", "%I:%M %p", "%I:%M%p", "%I %p", "%I%p"):
        try:
            return datetime.strptime(text, pattern).time()
        except ValueError:
            pass
    return None


def fmt_num(value):
    return str(int(value)) if float(value).is_integer() else str(value)


def get_deadline():
    while True:
        date_text = input("Enter due date (DD/MM/YYYY): ")
        time_text = input("Enter due time (HH:MM AM/PM): ")

        try:
            return datetime.strptime(
                date_text + " " + time_text,
                "%d/%m/%Y %I:%M %p"
            )
        except ValueError:
            print("Invalid date or time. Try again.")


def get_numeric_score(prompt):
    while True:
        score = input(prompt)

        if score == "":
            return None

        try:
            score = float(score)

            if score < 0:
                print("Score cannot be negative.")
            else:
                return score

        except ValueError:
            print("Please enter a numerical score or leave blank.")


def save_data():
    data = {
        "timetable": timetable,
        "assignments": [
            {
                **assignment,
                "deadline": assignment["deadline"].isoformat()
            }
            for assignment in assignments
        ]
    }

    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)


def load_data():
    try:
        with open(DATA_FILE, "r") as file:
            data = json.load(file)

        timetable.extend(data.get("timetable", []))

        for assignment in data.get("assignments", []):
            assignment["deadline"] = datetime.fromisoformat(
                assignment["deadline"]
            )
            assignments.append(assignment)

        sort_timetable()

    except FileNotFoundError:
        pass
    except (json.JSONDecodeError, ValueError, TypeError):
        print("Warning: Saved student data could not be loaded.")



def sort_timetable():
    """Keep the timetable in day-then-time order."""
    day_order = {day: number for number, day in enumerate(DAYS, 1)}

    def timetable_key(item):
        try:
            start = datetime.strptime(
                item["start_time"], "%I:%M %p"
            ).time()
        except (ValueError, KeyError):
            start = datetime.min.time()

        return (
            day_order.get(item.get("day", "").capitalize(), 8),
            start
        )

    timetable.sort(key=timetable_key)


def ask_class_times(prefix=""):
    start_time = input(f"Enter {prefix}class start time (HH:MM AM/PM): ")
    end_time = input(f"Enter {prefix}class end time (HH:MM AM/PM): ")

    try:
        start = datetime.strptime(start_time, "%I:%M %p")
        end = datetime.strptime(end_time, "%I:%M %p")

        if end <= start:
            print("End time must be after start time.")
            return None
    except ValueError:
        print("Invalid time format.")
        return None

    return start_time, end_time


def add_course():
    course = input("Enter course name: ").strip()

    if not course:
        print("Course name cannot be empty.")
        return

    day = input("Enter day: ").strip().capitalize()

    if day not in DAYS:
        print("Invalid day.")
        return

    times = ask_class_times()

    if times is None:
        return

    timetable.append({
        "course": course,
        "day": day,
        "start_time": times[0],
        "end_time": times[1]
    })

    sort_timetable()
    save_data()
    print("Course successfully added!")


def view_timetable():
    if not timetable:
        print("\nYour timetable is empty.")
        return

    print("\n===== YOUR WEEKLY CLASS TIMETABLE =====")

    for number, item in enumerate(timetable, start=1):
        print(
            f"{number}. {item['course']} - {item['day']} - "
            f"{item['start_time']} to {item['end_time']}"
        )


def view_daily_timetable():
    today = datetime.now().strftime("%A")

    print(f"\n===== TODAY'S TIMETABLE: {today.upper()} =====")

    found = False

    for item in timetable:
        if item["day"].capitalize() == today:
            print(
                f"{item['course']} - "
                f"{item['start_time']} to {item['end_time']}"
            )
            found = True

    if not found:
        print("You have no classes scheduled for today.")


def select_course(action):
    view_timetable()

    if not timetable:
        return None

    try:
        choice = int(input(f"\nEnter course number to {action}: "))

        if 1 <= choice <= len(timetable):
            return choice - 1
    except ValueError:
        print("Please enter a valid number.")
        return None

    print("Invalid course number.")
    return None


def edit_course_name():
    index = select_course("edit")

    if index is None:
        return

    new_name = input("Enter new course name: ").strip()

    if not new_name:
        print("Course name cannot be empty - nothing changed.")
        return

    timetable[index]["course"] = new_name
    save_data()
    print("Course successfully updated!")


def edit_day_time():
    index = select_course("edit")

    if index is None:
        return

    day = input("Enter new day: ").strip().capitalize()

    if day not in DAYS:
        print("Invalid day.")
        return

    times = ask_class_times("new ")

    if times is None:
        return

    timetable[index]["day"] = day
    timetable[index]["start_time"] = times[0]
    timetable[index]["end_time"] = times[1]

    sort_timetable()
    save_data()
    print("Day and time successfully updated!")


def delete_course():
    index = select_course("delete")

    if index is None:
        return

    timetable.pop(index)
    save_data()
    print("Course successfully deleted!")


def sort_and_show_timetable():
    sort_timetable()
    save_data()
    print("\nTimetable sorted by day and time.")
    view_timetable()


def timetable_manager():
    submenu("Class Timetable", [
        ("Add course (course, day, time)", add_course),
        ("Edit course", lambda: submenu("Edit Course", [
            ("Edit course name", edit_course_name),
            ("Edit day/time", edit_day_time),
        ])),
        ("Delete course", delete_course),
        ("Display timetable", lambda: submenu("Display Timetable", [
            ("Daily timetable", view_daily_timetable),
            ("Weekly timetable", view_timetable),
        ])),
        ("Sort timetable by day/time", sort_and_show_timetable),
    ])


def get_assignment_status(assignment):
    """Not Started / In Progress / Completed, or Overdue (worked out from the deadline)."""
    if (
        assignment["status"] != "Completed"
        and datetime.now() > assignment["deadline"]
    ):
        return "Overdue"

    return assignment["status"]


def display_assignments():
    if not assignments:
        print("No assignments available.")
        return

    print("\n===== ASSIGNMENTS =====")

    for number, assignment in enumerate(assignments, 1):
        print(f"\nAssignment {number}")
        print("Name:", assignment["name"])
        print("Course:", assignment["course"])
        print(
            "Deadline:",
            assignment["deadline"].strftime("%d/%m/%Y %I:%M %p")
        )
        print("Score:", assignment["score"])
        print("Status:", get_assignment_status(assignment))


def display_assignment_status():
    if not assignments:
        print("No assignments available.")
        return

    print("\n===== ASSIGNMENT STATUS =====")

    counts = {name: 0 for name in ASSIGNMENT_STATUS_ORDER}

    for assignment in assignments:
        counts[get_assignment_status(assignment)] += 1

    print("  ".join(f"{name}: {counts[name]}" for name in ASSIGNMENT_STATUS_ORDER))

    for name in ASSIGNMENT_STATUS_ORDER:
        group = [a for a in assignments if get_assignment_status(a) == name]

        if group:
            print(f"\n{name}:")

            for assignment in group:
                print(
                    f"  {assignment['name']} - {assignment['course']} - "
                    f"due {assignment['deadline'].strftime('%d/%m/%Y %I:%M %p')}"
                )


def select_assignment():
    display_assignments()

    if not assignments:
        return None

    try:
        number = int(input("Enter assignment number: "))

        if 1 <= number <= len(assignments):
            return number - 1

    except ValueError:
        pass

    print("Invalid assignment number.")
    return None


def add_assignment():
    name = input("Enter assignment name: ").strip()

    if not name:
        print("Assignment name cannot be empty.")
        return

    course = input("Enter course name: ").strip()

    if not course:
        print("Course name cannot be empty.")
        return

    deadline = get_deadline()

    score = get_numeric_score(
        "Enter score (leave blank if ungraded): "
    )

    assignments.append({
        "name": name,
        "course": course,
        "deadline": deadline,
        "score": score if score is not None else "Pending",
        "status": "Not Started"
    })

    save_data()
    print("Assignment added successfully!")


def edit_assignment_name():
    index = select_assignment()

    if index is None:
        return

    assignment = assignments[index]
    assignment["name"] = (
        input("New assignment name (blank to keep): ").strip()
        or assignment["name"]
    )
    save_data()
    print("Assignment updated successfully!")


def edit_assignment_course():
    index = select_assignment()

    if index is None:
        return

    assignment = assignments[index]
    assignment["course"] = (
        input("New course name (blank to keep): ").strip()
        or assignment["course"]
    )
    save_data()
    print("Assignment updated successfully!")


def edit_assignment_deadline():
    index = select_assignment()

    if index is None:
        return

    assignments[index]["deadline"] = get_deadline()
    save_data()
    print("Assignment updated successfully!")


def edit_assignment_score():
    index = select_assignment()

    if index is None:
        return

    new_score = get_numeric_score("New score (blank to keep): ")

    if new_score is not None:
        assignments[index]["score"] = new_score
        save_data()
        print("Assignment updated successfully!")
    else:
        print("No changes made.")


def update_status():
    """Set Not Started / In Progress / Completed. Overdue is automatic."""
    index = select_assignment()

    if index is None:
        return

    print("1. Not Started")
    print("2. In Progress")
    print("3. Completed")
    print("(Overdue is set automatically when the deadline has passed.)")

    statuses = {
        "1": "Not Started",
        "2": "In Progress",
        "3": "Completed"
    }

    choice = input("Select status: ")

    if choice in statuses:
        assignments[index]["status"] = statuses[choice]
        save_data()
        print("Current status:", get_assignment_status(assignments[index]))
    else:
        print("Invalid status option.")


def delete_assignment():
    index = select_assignment()

    if index is None:
        return

    assignments.pop(index)
    save_data()
    print("Assignment deleted successfully!")


def assignment_manager():
    submenu("Assignment Manager", [
        ("Add assignment (name, course, date/time, score)", add_assignment),
        ("Edit assignment", lambda: submenu("Edit Assignment", [
            ("Edit assignment name", edit_assignment_name),
            ("Edit course", edit_assignment_course),
            ("Edit date/time", edit_assignment_deadline),
            ("Edit scores", edit_assignment_score),
        ])),
        ("Assignment status (not started / in progress / completed)", update_status),
        ("Delete assignment", delete_assignment),
        ("Display assignment", lambda: submenu("Display Assignment", [
            ("Display assignments", display_assignments),
            ("Display assignment status (incl. overdue)", display_assignment_status),
        ])),
    ])


def exam_when(record):
    """The date + time of a record as one datetime (used for sorting)."""
    day = parse_date(record.get("date", "")) or date.min
    at = parse_time(record.get("time", "")) or datetime.min.time()
    return datetime.combine(day, at)


def get_exam_status(record, today=None):
    """Completed / Missed / Today / Upcoming. Anything with a score is Completed."""
    if str(record.get("status", "")).casefold() == "completed" or record.get("score") is not None:
        return "Completed"
    today = today or date.today()
    day = exam_when(record).date()
    if day < today:
        return "Missed"
    return "Today" if day == today else "Upcoming"


def when_text(record):
    return exam_when(record).strftime("%d %b %Y %I:%M %p")


def marks_text(record):
    score, total = record["score"], record["total"]
    if score is None:
        return f"-/{fmt_num(total)}" if total else "-"
    percent = Decimal(str(round(score / total * 100, 6))).quantize(Decimal("0.1"), ROUND_HALF_UP)
    return f"{fmt_num(score)}/{fmt_num(total)} ({percent}%)"


def print_rows(headers, rows):
    widths = [max(len(h), *(len(row[i]) for row in rows)) for i, h in enumerate(headers)]
    line = "  ".join(h.ljust(w) for h, w in zip(headers, widths))
    print("  " + line)
    print("  " + "-" * len(line))
    for row in rows:
        print("  " + "  ".join(cell.ljust(w) for cell, w in zip(row, widths)))


def ask(prompt, required=True):
    """Ask for text. 'cancel' stops the whole action."""
    while True:
        value = input(f"  {prompt}: ").strip()
        if value.casefold() == "cancel":
            raise Cancelled
        if value or not required:
            return value
        print("  This can't be empty (or type 'cancel').")


def ask_date(current=None):
    label = "Date (e.g. 2026-12-15 or 15/12/2026)"
    if current:
        label += f" [{current.strftime('%d %b %Y')}]"
    while True:
        raw = ask(label, required=current is None)
        if not raw:
            return current
        day = parse_date(raw)
        if day:
            print(f"    -> {day.strftime('%A, %d %B %Y')}")
            return day
        print("  Couldn't read that date. Try 2026-12-15 or 15/12/2026.")


def ask_time(current=None):
    label = "Time (e.g. 14:30 or 2:30 PM)"
    if current:
        label += f" [{current.strftime('%I:%M %p')}]"
    while True:
        raw = ask(label, required=current is None)
        if not raw:
            return current
        at = parse_time(raw)
        if at:
            print(f"    -> {at.strftime('%I:%M %p')}")
            return at
        print("  Couldn't read that time. Try 14:30 or 2:30 PM.")


def parse_number(text):
    try:
        value = float(text)
    except ValueError:
        return None
    if not math.isfinite(value) or abs(value) > 1e9:
        return None
    return int(value) if value.is_integer() else value


def ask_type(current=None):
    label = "Type: 1 = Test, 2 = Exam"
    if current:
        label += f" [{current}]"
    while True:
        raw = ask(label, required=current is None).casefold()
        if not raw:
            return current
        if raw in ("1", "test", "t"):
            return "Test"
        if raw in ("2", "exam", "e", "examination"):
            return "Exam"
        print("  Please enter 1 (Test) or 2 (Exam).")


def ask_marks(current_score=None, current_total=None):
    """Ask for total marks, then the score. Returns (score, total).

    Blank total/score keeps the current value (or skips it when there is none).
    Typing 'clear' at the score prompt removes a saved score.
    """
    total = current_total
    while True:
        label = "Total marks, e.g. 100"
        label += f" [{fmt_num(current_total)}]" if current_total else " (blank = skip)"
        raw = ask(label, required=False)
        if not raw:
            break
        value = parse_number(raw)
        if value is not None and value > 0:
            total = value
            break
        print("  Total marks must be a number above 0.")
    if not total:
        return None, None

    score = current_score
    while True:
        label = "Score obtained"
        if current_score is not None:
            label += f" [{fmt_num(current_score)}] (blank = keep, 'clear' = remove)"
        else:
            label += " (blank = not marked yet)"
        raw = ask(label, required=False)
        if not raw:
            break
        if raw.casefold() == "clear":
            score = None
            break
        value = parse_number(raw)
        if value is not None and value >= 0:
            score = value
            if value > total:
                print("    (above full marks - counted as bonus marks)")
            break
        print("  Score must be a number, 0 or more.")
    return score, total


def confirm(question):
    while True:
        answer = input(f"  {question} (y/n): ").strip().casefold()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no", "cancel"):
            return False
        print("  Please answer y or n.")

def _num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if not math.isfinite(value):
        return None
    return int(value) if float(value).is_integer() else float(value)


def _clean(raw):
    """Turn a stored record into a complete, valid one (or None if unusable)."""
    if not isinstance(raw, dict):
        return None
    course = str(raw.get("course") or "").strip()
    day = parse_date(raw.get("date", ""))
    if not course or day is None:
        return None
    at = parse_time(raw.get("time", ""))
    total, score = _num(raw.get("total")), _num(raw.get("score"))
    if total is not None and total <= 0:
        total = None
    if score is not None and (score < 0 or total is None):
        score = None
    kind = "Exam" if str(raw.get("type", "")).strip().casefold().startswith("exam") else "Test"
    return {
        "id": raw.get("id") if isinstance(raw.get("id"), int) and not isinstance(raw.get("id"), bool) else None,
        "course": course,
        "type": kind,
        "title": str(raw.get("title") or "").strip() or "Untitled",
        "date": day.isoformat(),
        "time": at.strftime("%H:%M") if at else "00:00",
        "status": "Completed" if str(raw.get("status", "")).casefold() == "completed" else "Scheduled",
        "score": score,
        "total": total,
    }


class ExamManager:

    def __init__(self, path=None, course_source=None):
        self.path = path or EXAMS_FILE
        self.course_source = course_source   
        self.records = []
        self.load_error = None
        self._skipped = []     
        self._backed_up = False
        self.load()

    
    def load(self):
        self.records, self._skipped = [], []
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            return
        except (OSError, ValueError):
            data = None
        if not isinstance(data, list):
            self.load_error = (f"{os.path.basename(self.path)} could not be read. "
                               "A backup copy (.bak) is kept if you save new data.")
            return
        for raw in data:
            record = _clean(raw)
            if record is None:
                self._skipped.append(raw)
            else:
                self.records.append(record)
        used = set()
        for record in self.records:
            if record["id"] is not None and record["id"] not in used:
                used.add(record["id"])
            else:
                record["id"] = None
        next_id = max(used, default=0) + 1
        for record in self.records:
            if record["id"] is None:
                record["id"] = next_id
                used.add(next_id)
                next_id += 1

    def save(self):
        """Write exams.json safely. Returns True on success."""
        try:
            if self.load_error and not self._backed_up and os.path.exists(self.path):
                shutil.copy2(self.path, self.path + ".bak")
                self._backed_up = True
            temp = self.path + ".tmp"
            with open(temp, "w", encoding="utf-8") as f:
                json.dump(self.records + self._skipped, f, indent=2)
            os.replace(temp, self.path)
            return True
        except OSError as error:
            print(f"  ERROR: could not save ({error}). Your change was NOT saved.")
            return False

    
    def ordered(self, records=None):
        return sorted(self.records if records is None else records, key=exam_when)

    def known_courses(self):
        """Course names already used in the timetable, assignments and exams."""
        names = {}
        outside = self.course_source() if self.course_source else []
        for source in (outside, self.records):
            for item in source:
                if isinstance(item, dict) and item.get("course"):
                    name = str(item["course"]).strip()
                    names.setdefault(name.casefold(), name)
        return sorted(names.values(), key=str.casefold)

    def ask_course(self, current=None):
        known = self.known_courses()
        if known:
            print("  Courses you already have: " + ", ".join(known))
        label = "Course (e.g. CS101)" + (f" [{current}]" if current else "")
        raw = ask(label, required=current is None)
        if not raw:
            return current
        return next((name for name in known if name.casefold() == raw.casefold()), raw)

    def needs_setup(self):
        """Message for the 'finish set up' notice (or None)."""
        if not self.records:
            return "Test/Examination Manager has no tests or exams yet - add one."
        return None

    def show_table(self, records, numbered=True):
        rows = []
        for number, r in enumerate(records, 1):
            row = (r["type"], r["title"], r["course"], when_text(r), marks_text(r), get_exam_status(r))
            rows.append((str(number),) + row if numbered else row)
        headers = ("Type", "Title", "Course", "When", "Marks", "Status")
        print_rows(("#",) + headers if numbered else headers, rows)

    def pick(self, action, records=None):
        """Let the user choose one record by number. Returns it, or None."""
        records = self.ordered(records)
        if not records:
            print("  Nothing to choose from yet.")
            return None
        print(f"\n  Choose the test/exam to {action}:")
        self.show_table(records)
        while True:
            raw = ask("Number (or 'cancel')")
            if raw.isdigit() and 1 <= int(raw) <= len(records):
                return records[int(raw) - 1]
            print(f"  Enter a number from 1 to {len(records)}.")

    def _next_id(self):
        return max((r["id"] for r in self.records), default=0) + 1

   
    def add_exam(self):
        print("\nADD TEST/EXAM  (type 'cancel' at any prompt to stop)")
        kind = ask_type()
        title = ask("Title (e.g. Midterm, Quiz 1)")
        course = self.ask_course()
        day = ask_date()
        at = ask_time()
        score, total = ask_marks()
        duplicate = any(
            r["course"].casefold() == course.casefold() and r["title"].casefold() == title.casefold()
            and r["date"] == day.isoformat() for r in self.records
        )
        if duplicate and not confirm("A test/exam with the same course, title and date exists. Add anyway?"):
            raise Cancelled
        record = {
            "id": self._next_id(), "course": course, "type": kind, "title": title,
            "date": day.isoformat(), "time": at.strftime("%H:%M"),
            "status": "Completed" if score is not None else "Scheduled",
            "score": score, "total": total,
        }
        self.records.append(record)
        if self.save():
            print(f"\n  Added: {kind} '{title}' for {course} on {when_text(record)} "
                  f"[{get_exam_status(record)}]")
        else:
            self.records.remove(record)

    
    def _edit(self, action, change):
        record = self.pick(action)
        if record is None:
            return
        backup = dict(record)
        change(record)
        if record == backup:
            print("  No changes made.")
        elif self.save():
            print(f"  Updated: {record['type']} '{record['title']}' - {record['course']}, "
                  f"{when_text(record)} [{get_exam_status(record)}]")
        else:
            record.update(backup)

    def edit_details(self):
        def change(r):
            print("  Press Enter to keep the current value.")
            r["type"] = ask_type(r["type"])
            title = ask(f"Title [{r['title']}]", required=False)
            r["title"] = title or r["title"]
        self._edit("edit", change)

    def edit_course(self):
        def change(r):
            r["course"] = self.ask_course(r["course"])
        self._edit("change the course of", change)

    def edit_datetime(self):
        def change(r):
            print("  Press Enter to keep the current value.")
            r["date"] = ask_date(parse_date(r["date"])).isoformat()
            r["time"] = ask_time(parse_time(r["time"])).strftime("%H:%M")
        self._edit("reschedule", change)

    def edit_scores(self):
        def change(r):
            print("  Press Enter to keep the current value.")
            r["score"], r["total"] = ask_marks(r["score"], r["total"])
            if r["score"] is not None:
                r["status"] = "Completed"
        self._edit("add/edit scores for", change)

    def edit_menu(self):
        submenu("Edit Test/Exam", [
            ("Edit test/exam (type, title)", self.edit_details),
            ("Edit course", self.edit_course),
            ("Edit date/time", self.edit_datetime),
            ("Edit scores", self.edit_scores),
        ])

    
    def show_status(self, name):
        found = self.ordered([r for r in self.records if get_exam_status(r) == name])
        print(f"\n{name.upper()} TESTS & EXAMS")
        if not found:
            print(f"  None ({name.lower()}).")
            return
        self.show_table(found, numbered=False)

    def mark_completed(self):
        pending = [r for r in self.records if get_exam_status(r) != "Completed"]
        if not pending:
            print("  Everything is already completed.")
            return
        record = self.pick("mark as completed", pending)
        if record is None:
            return
        record["status"] = "Completed"
        if self.save():
            print(f"  '{record['title']}' marked as completed. Add its score under Edit > Edit scores.")
        else:
            record["status"] = "Scheduled"

    def mark_not_completed(self):
        options = [r for r in self.records if get_exam_status(r) == "Completed" and r["score"] is None]
        if not options:
            print("  Nothing to reopen. (Items with a score stay completed - "
                  "remove the score under Edit > Edit scores first.)")
            return
        record = self.pick("mark as NOT completed", options)
        if record is None:
            return
        record["status"] = "Scheduled"
        if self.save():
            print(f"  '{record['title']}' is now {get_exam_status(record)}.")
        else:
            record["status"] = "Completed"

    def status_menu(self):
        submenu("Test/Exam Status", [
            ("Today", lambda: self.show_status("Today")),
            ("Upcoming", lambda: self.show_status("Upcoming")),
            ("Missed", lambda: self.show_status("Missed")),
            ("Completed", lambda: self.show_status("Completed")),
            ("Mark a test/exam as completed", self.mark_completed),
            ("Mark a test/exam as NOT completed", self.mark_not_completed),
        ])

    
    def delete_exam(self):
        record = self.pick("delete")
        if record is None:
            return
        if not confirm(f"Delete {record['type']} '{record['title']}' ({record['course']})? This can't be undone"):
            print("  Not deleted.")
            return
        index = self.records.index(record)
        self.records.remove(record)
        if self.save():
            print("  Deleted.")
        else:
            self.records.insert(index, record)

    
    def display_all(self):
        print("\nALL TESTS & EXAMS")
        if not self.records:
            print("  No tests or exams yet. Use 'Add test/exam' to create one.")
            return
        self.show_table(self.ordered())

    def display_status(self):
        print("\nTEST/EXAM STATUS")
        if not self.records:
            print("  No tests or exams yet. Use 'Add test/exam' to create one.")
            return
        counts = {}
        for r in self.records:
            status = get_exam_status(r)
            counts[status] = counts.get(status, 0) + 1
        print("  " + "  ".join(f"{name}: {counts.get(name, 0)}" for name in EXAM_STATUS_ORDER))
        for name in EXAM_STATUS_ORDER:
            found = self.ordered([r for r in self.records if get_exam_status(r) == name])
            if found:
                print(f"\n  {name}:")
                self.show_table(found, numbered=False)

    def display_menu(self):
        submenu("Display Test/Exam", [
            ("Display T/E", self.display_all),
            ("Display T/E status", self.display_status),
        ])

    
    def menu(self):
        def notice():
            if self.load_error:
                print(f"  ** Warning: {self.load_error}")
            note = self.needs_setup()
            if note:
                print(f"  ** Setup needed: {note}")

        submenu("Test/Examination Manager", [
            ("Add test/exam", self.add_exam),
            ("Edit test/exam", self.edit_menu),
            ("Test/exam status", self.status_menu),
            ("Delete test/exam", self.delete_exam),
            ("Display test/exam", self.display_menu),
        ], header=notice)



exam_manager = ExamManager(course_source=lambda: timetable + assignments)



def graded_exams():
    return [r for r in exam_manager.ordered() if r["score"] is not None and r["total"]]


def display_grades():
    graded_assignments = [
        a for a in assignments if isinstance(a["score"], (int, float))
    ]
    exams_with_scores = graded_exams()

    if not assignments and not exam_manager.records:
        print("\nNo assignment or test/exam records available.")
        return

    print("\n===== GRADE TRACKER =====")

   
    print("\n--- ASSIGNMENTS ---")

    if not assignments:
        print("No assignments available.")

    course_scores = {}

    for assignment in assignments:
        print(
            f"{assignment['course']} - "
            f"{assignment['name']}: {assignment['score']}"
        )

        if isinstance(assignment["score"], (int, float)):
            course_scores.setdefault(assignment["course"], []).append(
                assignment["score"]
            )

    if course_scores:
        print("\nAssignment course averages:")

        for course, scores in course_scores.items():
            print(f"  {course}: {sum(scores) / len(scores):.2f}")

        all_scores = [s for scores in course_scores.values() for s in scores]
        print(f"  Overall assignment average: {sum(all_scores) / len(all_scores):.2f}")
    elif assignments:
        print("No graded assignments yet.")

    
    print("\n--- TESTS/EXAMINATIONS ---")

    if not exam_manager.records:
        print("No tests or exams available.")
    else:
        for record in exam_manager.ordered():
            print(
                f"{record['course']} - {record['title']} ({record['type']}): "
                f"{marks_text(record)}"
            )

    if exams_with_scores:
        percents = {}

        for r in exams_with_scores:
            percents.setdefault(r["course"], []).append(r["score"] / r["total"] * 100)

        print("\nTest/exam course averages (percent):")

        for course, values in percents.items():
            print(f"  {course}: {sum(values) / len(values):.1f}%")

        everything = [v for values in percents.values() for v in values]
        print(f"  Overall test/exam average: {sum(everything) / len(everything):.1f}%")
    elif exam_manager.records:
        print("No graded tests or exams yet.")

def show_dashboard_assignments():
    if not assignments:
        print("Assignment Manager is not set up yet.")
        return

    for assignment in assignments:
        print(
            assignment["name"],
            "-",
            assignment["course"],
            "-",
            get_assignment_status(assignment)
        )


def show_dashboard_examinations():
    if not exam_manager.records:
        print("Test/Examination Manager is not set up yet.")
        return

    exam_manager.show_table(exam_manager.ordered(), numbered=False)


def academic_dashboard():
    print("\n" + "=" * 45)
    print("             ACADEMIC DASHBOARD")
    print("=" * 45)

    print("\n--- DAILY TIMETABLE ---")
    view_daily_timetable()

    print("\n--- ASSIGNMENTS AND STATUS ---")
    show_dashboard_assignments()

    print("\n--- TESTS/EXAMINATIONS AND STATUS ---")
    show_dashboard_examinations()

    print("\n--- GRADES ---")
    display_grades()

    print("\n" + "=" * 45)


def login():
    """Ask for username/password (creates the account the first time)."""
    try:
        with open(LOGIN_FILE, "r") as file:
            saved_username = file.readline().strip()
            saved_password = file.readline().strip()

    except FileNotFoundError:
        print("\nNo account found. Please create an account.")

        username = input("Create username: ")
        password = input("Create password: ")

        with open(LOGIN_FILE, "w") as file:
            file.write(username + "\n")
            file.write(password + "\n")

        print("\nAccount successfully created!")
        return True

    print("\nPlease log in.")

    while True:
        username = input("Enter username: ")
        password = input("Enter password: ")

        if username == saved_username and password == saved_password:
            print("\nLogin successful!")
            return True

        print("\nIncorrect username or password. Try again.")


def setup_notices():
    """Menu options that still need the user to enter something."""
    notices = []

    if not timetable:
        notices.append("1. Class Timetable - no courses yet. Add your first course.")

    if not assignments:
        notices.append("2. Assignment Manager - no assignments yet. Add one.")

    if not exam_manager.records:
        notices.append("3. Test/Examination Manager - no tests or exams yet. Add one.")

    has_scores = (
        any(isinstance(a["score"], (int, float)) for a in assignments)
        or bool(graded_exams())
    )

    if not has_scores:
        notices.append(
            "4. Grade Tracker - no scores yet. Add scores to an assignment "
            "or a test/exam."
        )

    return notices


def show_setup_notice():
    notices = setup_notices()

    if exam_manager.load_error:
        print(f"\n** Warning: {exam_manager.load_error}")

    if notices:
        print("\n----- FINISH SETTING UP THE SYSTEM -----")

        for notice in notices:
            print("  " + notice)

        print("----------------------------------------")

def main():
    print("Welcome, Student Organization System")

    login()
    load_data()

    while True:
        show_setup_notice()

        print("\n===== MAIN MENU =====")
        print("1. Class Timetable")
        print("2. Assignment Manager")
        print("3. Test/Examination Manager")
        print("4. Grade Tracker")
        print("5. Academic Dashboard")
        print("6. Exit")

        main_choice = input("\nSelect an option: ").strip()

        if main_choice == "1":
            timetable_manager()

        elif main_choice == "2":
            assignment_manager()

        elif main_choice == "3":
            exam_manager.menu()

        elif main_choice == "4":
            display_grades()

        elif main_choice == "5":
            academic_dashboard()

        elif main_choice == "6":
            print("\nThank you for using the Student Organization System!")
            break

        else:
            print("\nInvalid selection. Please try again.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
