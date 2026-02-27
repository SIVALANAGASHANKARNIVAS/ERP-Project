import hashlib
import random
from datetime import date, timedelta

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .models import Student


def _rng_for_student(student, salt):
    seed_input = f"{student.user.username}:{salt}"
    seed = int(hashlib.sha256(seed_input.encode("utf-8")).hexdigest()[:16], 16)
    return random.Random(seed)


def _student_dataset():
    return Student.objects.select_related("user").order_by("user__username")


def _current_student(request):
    if request.user.role != "student":
        return None
    return Student.objects.select_related("user").filter(user=request.user).first()


def _student_courses(student):
    course_pool = [
        ("24CS2101", "Data Structures"),
        ("24CS2102", "Operating Systems"),
        ("24CS2103", "Database Management Systems"),
        ("24CS2104", "Computer Networks"),
        ("24CS2105", "Software Engineering"),
        ("24CS2106", "Design and Analysis of Algorithms"),
        ("24CS2107", "Artificial Intelligence"),
        ("24CS2108", "Machine Learning"),
    ]
    faculty_names = ["5000", "5001", "5002", "5003", "5004", "5005"]
    rng = _rng_for_student(student, "cse-courses")
    selected = rng.sample(course_pool, 5)

    courses = []
    for code, name in selected:
        courses.append(
            {
                "code": code,
                "name": name,
                "credits": rng.choice([3, 4]),
                "faculty": rng.choice(faculty_names),
                "handout": f"{name} Handout v{rng.randint(1, 4)}.{rng.randint(0, 9)}",
                "syllabus": f"{name}: Unit 1 to Unit 5 with tutorials and assignments.",
            }
        )
    return courses

@login_required
def student_list(request):
    students = _student_dataset()
    return render(request, "students/student_list.html", {"students": students})


@login_required
def hostel_information(request):
    student = _current_student(request)
    if not student:
        return redirect("home")

    hostels = [
        "A Block Residency",
        "Boys Central Hostel",
        "Ganga Hostel",
        "Krishna Hostel",
        "Saraswati Hostel",
        "Everest Residence",
    ]
    wardens = [
        "Mr. Prakash",
        "Ms. Anita",
        "Mr. Raghav",
        "Ms. Kavya",
        "Mr. Salman",
    ]

    rng = _rng_for_student(student, "hostel")
    row = {
        "username": student.user.username,
        "roll_number": student.roll_number,
        "hostel_name": rng.choice(hostels),
        "block": f"{chr(ord('A') + rng.randint(0, 5))}-Block",
        "room": f"{rng.randint(100, 599)}",
        "warden": rng.choice(wardens),
        "bed_type": rng.choice(["Single", "Double", "Shared-3"]),
    }

    return render(request, "students/hostel_information.html", {"row": row})


@login_required
def cgpa_overview(request):
    student = _current_student(request)
    if not student:
        return redirect("home")

    subjects = [
        "Data Structures",
        "Operating Systems",
        "Database Management Systems",
        "Computer Networks",
        "Software Engineering",
    ]

    rng = _rng_for_student(student, "cgpa")
    subject_scores = {}
    for subject in subjects:
        subject_scores[subject] = round(rng.uniform(6.2, 9.9), 2)
    overall = round(sum(subject_scores.values()) / len(subject_scores), 2)
    row = {
        "username": student.user.username,
        "roll_number": student.roll_number,
        "subject_scores": subject_scores,
        "overall_cgpa": overall,
    }

    return render(
        request,
        "students/cgpa_overview.html",
        {"row": row, "subjects": subjects},
    )


@login_required
def exam_session(request):
    student = _current_student(request)
    if not student:
        return redirect("home")

    halls = ["Hall-A1", "Hall-B2", "Hall-C1", "Hall-D3", "Seminar Hall", "Main Block 204"]
    sessions = ["Morning Session", "Afternoon Session"]
    base_date = date(2026, 3, 10)

    rng = _rng_for_student(student, "exam")
    exam_date = base_date + timedelta(days=rng.randint(0, 18))
    row = {
        "username": student.user.username,
        "roll_number": student.roll_number,
        "exam_date": exam_date,
        "session": rng.choice(sessions),
        "hall": rng.choice(halls),
        "room": f"R-{rng.randint(101, 520)}",
        "seat_no": f"S{rng.randint(1, 999):03d}{rng.randint(10, 99)}",
    }

    return render(request, "students/exam_session.html", {"row": row})


@login_required
def fee_payments(request):
    student = _current_student(request)
    if not student:
        return redirect("home")

    payment_heads = [
        "Tuition Fee",
        "Hostel Fee",
        "Exam Fee",
        "Library Fee",
        "Transport Fee",
    ]

    rng = _rng_for_student(student, "fees")
    paid_items = []
    total_paid = 0
    for head in payment_heads:
        amount = rng.choice([2500, 3200, 4500, 6000, 7500, 9200])
        status = rng.choice(["Paid", "Paid", "Pending"])
        due_date = date(2026, rng.randint(1, 6), rng.randint(1, 28))
        if status == "Paid":
            total_paid += amount
        paid_items.append(
            {
                "head": head,
                "amount": amount,
                "status": status,
                "due_date": due_date,
            }
        )
    row = {
        "username": student.user.username,
        "roll_number": student.roll_number,
        "items": paid_items,
        "total_paid": total_paid,
    }

    return render(request, "students/fee_payments.html", {"row": row})


@login_required
def student_profile(request):
    student = _current_student(request)
    if not student:
        return redirect("home")

    rng = _rng_for_student(student, "profile")
    profile = {
        "name": student.user.username,
        "roll_number": student.roll_number,
        "registration_no": f"REG{rng.randint(100000, 999999)}",
        "department": student.department,
        "year": student.year,
        "semester": rng.choice([3, 4, 5, 6]),
        "email": f"{student.user.username}@student.erp.edu",
        "phone": f"+91 9{rng.randint(100000000, 999999999)}",
        "alt_phone": f"+91 8{rng.randint(100000000, 999999999)}",
        "section": rng.choice(["A", "B", "C"]),
        "batch": rng.choice(["2023-2027", "2024-2028"]),
        "mentor": rng.choice(["Dr. Meena", "Dr. Arjun", "Prof. Kavita", "Prof. Nikhil"]),
        "address": f"Hostel {rng.choice(['A', 'B', 'C'])}-Block, Room {rng.randint(101, 599)}",
        "blood_group": rng.choice(["A+", "B+", "O+", "AB+", "A-", "B-", "O-"]),
        "guardian_name": rng.choice(["Ramesh Kumar", "Sowmya Devi", "Anand Rao", "Shalini Verma"]),
        "guardian_phone": f"+91 9{rng.randint(100000000, 999999999)}",
        "aadhaar_last4": f"{rng.randint(1000, 9999)}",
        "nationality": "Indian",
        "category": rng.choice(["General", "OBC", "SC", "ST"]),
        "current_cgpa": round(rng.uniform(6.5, 9.8), 2),
        "attendance_percent": round(rng.uniform(70, 96), 1),
        "backlogs": rng.choice([0, 0, 1]),
        "library_books_issued": rng.randint(0, 4),
        "hostel_fee_status": rng.choice(["Paid", "Pending"]),
        "scholarship_status": rng.choice(["Approved", "Pending", "Not Applied"]),
        "transport_route": rng.choice(["Route 1", "Route 2", "Route 3", "N/A"]),
        "last_profile_update": date(2026, rng.randint(1, 2), rng.randint(1, 27)),
    }
    return render(request, "students/profile.html", {"profile": profile})


@login_required
def student_course_details(request):
    student = _current_student(request)
    if not student:
        return redirect("home")
    courses = _student_courses(student)
    return render(request, "students/course_details.html", {"student": student, "courses": courses})


@login_required
def student_timetable(request):
    student = _current_student(request)
    if not student:
        return redirect("home")

    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    periods = list(range(1, 14))
    timetable_map = {(day, period): "-" for day in days for period in periods}
    courses = _student_courses(student)
    for day in days:
        rng = _rng_for_student(student, f"tt-{day}")
        used_slots = sorted(rng.sample(periods, 4))
        for idx, p in enumerate(used_slots):
            course = courses[(idx + days.index(day)) % len(courses)]
            room = f"C{rng.randint(101, 409)}"
            timetable_map[(day, p)] = f"{course['code']} - {course['name']} ({room})"

    rows = []
    for day in days:
        rows.append({"day": day, "periods": [timetable_map[(day, p)] for p in periods]})

    return render(
        request,
        "students/timetable.html",
        {"periods": periods, "rows": rows, "courses": courses},
    )
