import hashlib
import random
from datetime import date, timedelta

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from academics.models import Attendance, Grade, Timetable
from students.models import Student
from .models import Teacher


def _rng_for_text(text, salt):
    seed_text = f"{text}:{salt}"
    seed = int(hashlib.sha256(seed_text.encode("utf-8")).hexdigest()[:16], 16)
    return random.Random(seed)


def _is_faculty(user):
    return user.role == "teacher"


def _faculty_or_home(request):
    if _is_faculty(request.user):
        return None
    return redirect("home")

@login_required
def teacher_list(request):
    if not _is_faculty(request.user):
        return redirect("home")
    teachers = Teacher.objects.all()
    return render(request, "teachers/teacher_list.html", {"teachers": teachers})


@login_required
def faculty_student_info(request):
    redirect_resp = _faculty_or_home(request)
    if redirect_resp:
        return redirect_resp

    student = None
    grades = []
    attendance_summary = {}
    entered_id = request.GET.get("student_id", "").strip()

    if entered_id:
        student = Student.objects.select_related("user").filter(user__username=entered_id).first()
        if student:
            grades = Grade.objects.filter(student=student).order_by("subject")
            attendance_qs = Attendance.objects.filter(student=student)
            present = attendance_qs.filter(status=True).count()
            absent = attendance_qs.filter(status=False).count()
            total = present + absent
            attendance_summary = {
                "present": present,
                "absent": absent,
                "percentage": round((present / total * 100) if total else 0, 2),
            }

    context = {
        "entered_id": entered_id,
        "student": student,
        "grades": grades,
        "attendance_summary": attendance_summary,
    }
    return render(request, "teachers/faculty_student_info.html", context)


@login_required
def faculty_attendance(request):
    redirect_resp = _faculty_or_home(request)
    if redirect_resp:
        return redirect_resp

    rng = _rng_for_text(request.user.username, "faculty-attendance")
    class_rows = []
    present_total = 0
    absent_total = 0
    start_date = date(2026, 2, 23)

    for i in range(1, 6):
        attended = rng.randint(1, 6)
        absent = rng.randint(0, 3)
        total = attended + absent
        percent = round((attended / total * 100) if total else 0, 2)
        present_total += attended
        absent_total += absent
        class_rows.append(
            {
                "class_no": f"CSE-{rng.randint(100, 499)}",
                "date": start_date + timedelta(days=i),
                "attended": attended,
                "absent": absent,
                "percentage": percent,
            }
        )

    grand_total = present_total + absent_total
    overall_percentage = round((present_total / grand_total * 100) if grand_total else 0, 2)

    context = {
        "class_rows": class_rows,
        "present_total": present_total,
        "absent_total": absent_total,
        "overall_percentage": overall_percentage,
    }
    return render(request, "teachers/faculty_attendance.html", context)


@login_required
def faculty_course_details(request):
    redirect_resp = _faculty_or_home(request)
    if redirect_resp:
        return redirect_resp

    teacher = get_object_or_404(Teacher, user=request.user)
    rng = _rng_for_text(teacher.user.username, "faculty-course-only")
    course_pool = [
        ("24CS2101", "Data Structures", "DS Unit-1 to Unit-5 with implementations"),
        ("24CS2102", "Operating Systems", "Process, Memory, File system, Scheduling"),
        ("24CS2103", "Database Management Systems", "SQL, Normalization, Transactions"),
        ("24CS2104", "Computer Networks", "OSI/TCP-IP, Routing, Switching"),
        ("24CS2105", "Software Engineering", "SDLC, Testing, Agile, DevOps basics"),
    ]

    rows = []
    for code, subject, syllabus in course_pool:
        rows.append(
            {
                "code": code,
                "course": subject,
                "credits": rng.choice([3, 4]),
                "handout": f"{subject} - Handout v{rng.randint(1, 5)}.{rng.randint(0, 9)}",
                "syllabus": syllabus,
                "faculty": teacher.user.username,
            }
        )

    return render(request, "teachers/faculty_course_details.html", {"rows": rows})


@login_required
def faculty_internals(request):
    redirect_resp = _faculty_or_home(request)
    if redirect_resp:
        return redirect_resp

    subjects = [
        "Data Structures",
        "Operating Systems",
        "Database Management Systems",
        "Computer Networks",
        "Software Engineering",
    ]

    entered_id = (request.POST.get("student_id") or request.GET.get("student_id") or "").strip()
    student = None
    grades = []

    if entered_id:
        student = Student.objects.select_related("user").filter(user__username=entered_id).first()
        if student:
            for subject in subjects:
                grade = Grade.objects.filter(student=student, subject=subject).first()
                if grade is None:
                    rng = _rng_for_text(f"{student.user.username}-{subject}", "internal-grade")
                    grade = Grade.objects.create(student=student, subject=subject, marks=rng.randint(55, 98))
                grades.append(grade)

    if request.method == "POST" and student and request.POST.get("action") == "save":
        for grade in grades:
            new_val = request.POST.get(f"marks_{grade.id}", "").strip()
            if new_val.isdigit():
                num = max(0, min(100, int(new_val)))
                if num != grade.marks:
                    grade.marks = num
                    grade.save(update_fields=["marks"])
        return redirect(f"{request.path}?student_id={student.user.username}")

    return render(
        request,
        "teachers/faculty_internals.html",
        {"entered_id": entered_id, "student": student, "grades": grades},
    )


@login_required
def faculty_timetable(request):
    redirect_resp = _faculty_or_home(request)
    if redirect_resp:
        return redirect_resp

    teacher = get_object_or_404(Teacher, user=request.user)
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    periods = list(range(1, 14))
    timetable_map = {(day, period): "-" for day in days for period in periods}

    entries = list(Timetable.objects.filter(teacher=teacher).order_by("day", "time"))

    if not entries:
        subjects = ["DS", "OS", "DBMS", "CN", "SE", "AI", "ML"]
        rooms = ["C201", "C204", "C305", "L101", "L202", "B402"]
        for day in days:
            rng = _rng_for_text(f"{teacher.user.username}-{day}", "tt")
            for p in rng.sample(periods, 4):
                timetable_map[(day, p)] = f"{rng.choice(subjects)} - Room {rng.choice(rooms)}"
    else:
        day_alias = {"Monday": "Mon", "Tuesday": "Tue", "Wednesday": "Wed", "Thursday": "Thu", "Friday": "Fri", "Saturday": "Sat"}
        for entry in entries:
            day_key = day_alias.get(entry.day, entry.day[:3].title())
            period = max(1, min(13, entry.time.hour - 7))
            timetable_map[(day_key, period)] = f"{entry.subject} - Room C{100 + period}"

    rows = []
    for day in days:
        row = {"day": day, "periods": [timetable_map[(day, p)] for p in periods]}
        rows.append(row)

    return render(request, "teachers/faculty_timetable.html", {"periods": periods, "rows": rows})


@login_required
def faculty_profile(request):
    redirect_resp = _faculty_or_home(request)
    if redirect_resp:
        return redirect_resp

    teacher = get_object_or_404(Teacher, user=request.user)
    rng = _rng_for_text(teacher.user.username, "faculty-profile")

    profile = {
        "name": teacher.user.username,
        "employee_id": f"FAC-{1000 + rng.randint(1, 8999)}",
        "department": rng.choice(["CSE", "ECE", "EEE", "MECH", "CIVIL"]),
        "designation": rng.choice(["Assistant Professor", "Associate Professor", "Senior Lecturer"]),
        "experience": f"{rng.randint(2, 18)} years",
        "qualification": rng.choice(["M.Tech", "Ph.D", "M.E", "M.Sc"]),
        "specialization": rng.choice(["AI/ML", "Networks", "Data Science", "Software Engineering", "Cyber Security"]),
        "email": f"{teacher.user.username}@erp.edu",
        "phone": f"+91 9{rng.randint(100000000, 999999999)}",
        "alt_phone": f"+91 8{rng.randint(100000000, 999999999)}",
        "cabin": f"Block {rng.choice(['A', 'B', 'C'])}-{rng.randint(101, 510)}",
        "subject": teacher.subject,
        "joining_date": date(2014 + rng.randint(0, 10), rng.randint(1, 12), rng.randint(1, 28)),
        "employment_type": rng.choice(["Permanent", "Contract"]),
        "workload_hours": rng.randint(12, 24),
        "research_publications": rng.randint(2, 26),
        "patents": rng.randint(0, 4),
        "projects_guided": rng.randint(5, 60),
        "mentor_section": rng.choice(["A", "B", "C"]),
        "subjects_handled_count": rng.randint(2, 6),
        "attendance_marking_status": rng.choice(["On Time", "Delayed"]),
        "last_profile_update": date(2026, rng.randint(1, 2), rng.randint(1, 27)),
    }

    return render(request, "teachers/faculty_profile.html", {"profile": profile})
