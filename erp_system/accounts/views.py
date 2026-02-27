import hashlib
import random
from datetime import date, timedelta

from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render

from accounts.forms import RoleLoginForm
from accounts.models import User
from students.models import Student
from teachers.models import Teacher
from academics.models import Attendance, Grade, StudentCourse, Timetable


class RoleLoginView(LoginView):
    template_name = "login.html"
    authentication_form = RoleLoginForm
    redirect_authenticated_user = True

    def get_initial(self):
        initial = super().get_initial()
        initial["role"] = "student"
        return initial


def _is_admin_user(user):
    return user.role in ("admin", "administrator")


def _admin_guard(request):
    if _is_admin_user(request.user):
        return None
    return redirect("home")


def _rng_for_text(text, salt):
    source = f"{text}:{salt}"
    seed = int(hashlib.sha256(source.encode("utf-8")).hexdigest()[:16], 16)
    return random.Random(seed)


@login_required
def dashboard(request):

    user = request.user
    role = user.role

    # STUDENT DASHBOARD
    if role == "student":
        student = Student.objects.filter(user=user).first()

        attendance = Attendance.objects.filter(student=student) if student else []
        grades = Grade.objects.filter(student=student) if student else []
        timetable = Timetable.objects.all()

        context = {
            "student": student,
            "attendance": attendance,
            "grades": grades,
            "timetable": timetable,
        }

        return render(request, "student_dashboard.html", context)

    # TEACHER DASHBOARD
    elif role == "teacher":
        teacher = Teacher.objects.filter(user=user).first()

        students = Student.objects.all()
        timetable = Timetable.objects.filter(teacher=teacher) if teacher else []
        attended_count = 3
        absent_count = 2
        attendance_percent = 60.0

        context = {
            "teacher": teacher,
            "students": students,
            "timetable": timetable,
            "attended_count": attended_count,
            "absent_count": absent_count,
            "attendance_percent": attendance_percent,
        }

        return render(request, "teacher_dashboard.html", context)

    elif role == "administrator":
        student_count = Student.objects.count()
        teacher_count = Teacher.objects.count()
        user_count = student_count + teacher_count
        attendance_count = Attendance.objects.count()
        grade_count = Grade.objects.count()
        academic_ops_count = attendance_count + grade_count

        context = {
            "student_count": student_count,
            "teacher_count": teacher_count,
            "user_count": user_count,
            "attendance_count": attendance_count,
            "grade_count": grade_count,
            "academic_ops_count": academic_ops_count,
            "timetable_count": Timetable.objects.count(),
        }
        return render(request, "administrator_dashboard.html", context)

    # ADMIN DASHBOARD
    else:
        context = {
            "student_count": Student.objects.count(),
            "teacher_count": Teacher.objects.count(),
            "attendance_count": Attendance.objects.count(),
            "grade_count": Grade.objects.count(),
        }

        return render(request, "admin_dashboard.html", context)


@login_required
def admin_student_info(request):
    guard = _admin_guard(request)
    if guard:
        return guard

    message = ""
    action = request.POST.get("action", "").strip()

    can_edit = request.user.role == "admin"

    if request.method == "POST" and not can_edit:
        message = "Edit actions are disabled for Administrator role."
    elif request.method == "POST":
        if action == "add_student":
            username = request.POST.get("new_username", "").strip()
            roll_number = request.POST.get("new_roll_number", "").strip() or username
            department = request.POST.get("new_department", "").strip() or "CSE"
            year = request.POST.get("new_year", "").strip() or "2"
            first_name = request.POST.get("new_first_name", "").strip()
            last_name = request.POST.get("new_last_name", "").strip()
            email = request.POST.get("new_email", "").strip()
            password = request.POST.get("new_password", "").strip()
            if username:
                if User.objects.filter(username=username).exists():
                    message = f"Student ID {username} already exists."
                else:
                    user = User.objects.create_user(
                        username=username,
                        password=password or (username[-5:] if len(username) >= 5 else "12345"),
                        role="student",
                        first_name=first_name,
                        last_name=last_name,
                        email=email,
                    )
                    Student.objects.create(
                        user=user,
                        roll_number=roll_number,
                        department=department,
                        year=int(year) if year.isdigit() else 2,
                    )
                    message = f"Student {username} added."

        elif action == "update_student":
            lookup_id = request.POST.get("student_id", "").strip()
            student = Student.objects.select_related("user").filter(user__username=lookup_id).first()
            if student:
                new_username = request.POST.get("username", "").strip() or student.user.username
                if new_username != student.user.username and User.objects.filter(username=new_username).exists():
                    message = f"Cannot update. Username {new_username} already exists."
                else:
                    student.user.username = new_username
                    student.user.role = "student"
                    student.user.first_name = request.POST.get("first_name", "").strip()
                    student.user.last_name = request.POST.get("last_name", "").strip()
                    student.user.email = request.POST.get("email", "").strip()
                    student.user.is_active = request.POST.get("is_active", "on") == "on"
                    reset_password = request.POST.get("password", "").strip()
                    if reset_password:
                        student.user.set_password(reset_password)
                        student.user.save()
                    else:
                        student.user.save(update_fields=["username", "role", "first_name", "last_name", "email", "is_active"])
                    student.roll_number = request.POST.get("roll_number", "").strip() or student.roll_number
                    student.department = request.POST.get("department", "").strip() or student.department
                    year_text = request.POST.get("year", "").strip()
                    if year_text.isdigit():
                        student.year = int(year_text)
                    student.save()
                    message = f"Student {student.user.username} updated."
            else:
                message = "Student not found."

        elif action == "delete_student":
            lookup_id = request.POST.get("student_id", "").strip()
            student = Student.objects.select_related("user").filter(user__username=lookup_id).first()
            if student:
                user_obj = student.user
                student.delete()
                user_obj.delete()
                message = f"Student {lookup_id} deleted."
            else:
                message = "Student not found."

    entered_id = (request.POST.get("student_id") or request.GET.get("student_id") or "").strip()
    selected_student = None
    if entered_id:
        selected_student = Student.objects.select_related("user").filter(user__username=entered_id).first()
        if not selected_student and not message:
            message = f"No student found for ID: {entered_id}"

    show_all = request.GET.get("show_all", "0") == "1"
    students = Student.objects.select_related("user").all().order_by("user__username") if show_all else []

    context = {
        "message": message,
        "entered_id": entered_id,
        "student": selected_student,
        "students": students,
        "show_all": show_all,
        "can_edit": can_edit,
    }
    return render(request, "admin/student_info.html", context)


@login_required
def admin_teacher_info(request):
    guard = _admin_guard(request)
    if guard:
        return guard

    message = ""
    action = request.POST.get("action", "").strip()

    can_edit = request.user.role == "admin"

    if request.method == "POST" and not can_edit:
        message = "Edit actions are disabled for Administrator role."
    elif request.method == "POST":
        if action == "add_teacher":
            username = request.POST.get("new_username", "").strip()
            subject = request.POST.get("new_subject", "").strip() or "General"
            first_name = request.POST.get("new_first_name", "").strip()
            last_name = request.POST.get("new_last_name", "").strip()
            email = request.POST.get("new_email", "").strip()
            password = request.POST.get("new_password", "").strip()
            if username:
                if User.objects.filter(username=username).exists():
                    message = f"Faculty ID {username} already exists."
                else:
                    user = User.objects.create_user(
                        username=username,
                        password=password or (username[-2:] if len(username) >= 2 else "11"),
                        role="teacher",
                        first_name=first_name,
                        last_name=last_name,
                        email=email,
                    )
                    Teacher.objects.create(user=user, subject=subject)
                    message = f"Faculty {username} added."

        elif action == "update_teacher":
            lookup_id = request.POST.get("teacher_id", "").strip()
            teacher = Teacher.objects.select_related("user").filter(user__username=lookup_id).first()
            if teacher:
                new_username = request.POST.get("username", "").strip() or teacher.user.username
                if new_username != teacher.user.username and User.objects.filter(username=new_username).exists():
                    message = f"Cannot update. Username {new_username} already exists."
                else:
                    teacher.user.username = new_username
                    teacher.user.role = "teacher"
                    teacher.user.first_name = request.POST.get("first_name", "").strip()
                    teacher.user.last_name = request.POST.get("last_name", "").strip()
                    teacher.user.email = request.POST.get("email", "").strip()
                    teacher.user.is_active = request.POST.get("is_active", "on") == "on"
                    reset_password = request.POST.get("password", "").strip()
                    if reset_password:
                        teacher.user.set_password(reset_password)
                        teacher.user.save()
                    else:
                        teacher.user.save(update_fields=["username", "role", "first_name", "last_name", "email", "is_active"])
                    teacher.subject = request.POST.get("subject", "").strip() or teacher.subject
                    teacher.save()
                    message = f"Faculty {teacher.user.username} updated."
            else:
                message = "Faculty not found."

        elif action == "delete_teacher":
            lookup_id = request.POST.get("teacher_id", "").strip()
            teacher = Teacher.objects.select_related("user").filter(user__username=lookup_id).first()
            if teacher:
                user_obj = teacher.user
                teacher.delete()
                user_obj.delete()
                message = f"Faculty {lookup_id} deleted."
            else:
                message = "Faculty not found."

    entered_id = (request.POST.get("teacher_id") or request.GET.get("teacher_id") or "").strip()
    selected_teacher = None
    if entered_id:
        selected_teacher = Teacher.objects.select_related("user").filter(user__username=entered_id).first()
        if not selected_teacher and not message:
            message = f"No faculty found for ID: {entered_id}"

    show_all = request.GET.get("show_all", "0") == "1"
    teachers = Teacher.objects.select_related("user").all().order_by("user__username") if show_all else []

    context = {
        "message": message,
        "entered_id": entered_id,
        "teacher": selected_teacher,
        "teachers": teachers,
        "show_all": show_all,
        "can_edit": can_edit,
    }
    return render(request, "admin/teacher_info.html", context)


@login_required
def admin_payments_info(request):
    guard = _admin_guard(request)
    if guard:
        return guard

    entered_id = request.GET.get("student_id", "").strip()
    student = None
    payments = []
    total = 0
    message = ""

    if entered_id:
        student = Student.objects.select_related("user").filter(user__username=entered_id).first()
        if not student:
            message = f"No student found for ID: {entered_id}"
        else:
            heads = ["Tuition Fee", "Hostel Fee", "Exam Fee", "Library Fee", "Transport Fee"]
            rng = _rng_for_text(entered_id, "admin-payment")
            for head in heads:
                amount = rng.choice([2500, 3000, 4500, 6000, 7500, 9500])
                status = rng.choice(["Paid", "Paid", "Pending"])
                due = date(2026, rng.randint(1, 6), rng.randint(1, 28))
                payments.append({"head": head, "amount": amount, "status": status, "due": due})
                if status == "Paid":
                    total += amount

    return render(
        request,
        "admin/payments_info.html",
        {"entered_id": entered_id, "student": student, "payments": payments, "total": total, "message": message},
    )


@login_required
def admin_attendance_lookup(request):
    guard = _admin_guard(request)
    if guard:
        return guard

    target_type = request.GET.get("type", "student").strip()
    entered_id = request.GET.get("id", "").strip()
    message = ""
    rows = []
    summary = {}

    if entered_id:
        if target_type == "faculty":
            teacher = Teacher.objects.select_related("user").filter(user__username=entered_id).first()
            if not teacher:
                message = f"No faculty found for ID: {entered_id}"
            else:
                rng = _rng_for_text(entered_id, "admin-fac-att")
                present = 0
                absent = 0
                for i in range(1, 6):
                    is_present = rng.choice([True, True, False])
                    present += 1 if is_present else 0
                    absent += 0 if is_present else 1
                    rows.append(
                        {
                            "date": date(2026, 2, 20) + timedelta(days=i),
                            "session": f"Session {i}",
                            "status": "Present" if is_present else "Absent",
                        }
                    )
                total = present + absent
                summary = {"present": present, "absent": absent, "percentage": round((present / total * 100), 2)}
        else:
            student = Student.objects.select_related("user").filter(user__username=entered_id).first()
            if not student:
                message = f"No student found for ID: {entered_id}"
            else:
                attendance_rows = list(Attendance.objects.filter(student=student).order_by("-date")[:20])
                if attendance_rows:
                    present = sum(1 for a in attendance_rows if a.status)
                    absent = len(attendance_rows) - present
                    rows = [{"date": a.date, "session": "Daily", "status": "Present" if a.status else "Absent"} for a in attendance_rows]
                    total = present + absent
                    summary = {"present": present, "absent": absent, "percentage": round((present / total * 100), 2)}
                else:
                    rng = _rng_for_text(entered_id, "admin-stu-att")
                    present = 0
                    absent = 0
                    for i in range(1, 11):
                        is_present = rng.choice([True, True, False])
                        present += 1 if is_present else 0
                        absent += 0 if is_present else 1
                        rows.append(
                            {
                                "date": date(2026, 2, 10) + timedelta(days=i),
                                "session": "Daily",
                                "status": "Present" if is_present else "Absent",
                            }
                        )
                    total = present + absent
                    summary = {"present": present, "absent": absent, "percentage": round((present / total * 100), 2)}

    context = {
        "target_type": target_type,
        "entered_id": entered_id,
        "rows": rows,
        "summary": summary,
        "message": message,
    }
    return render(request, "admin/attendance_lookup.html", context)


@login_required
def admin_profile(request):
    guard = _admin_guard(request)
    if guard:
        return guard

    rng = _rng_for_text(request.user.username, "admin-profile")
    role_label = "Administrator" if request.user.role == "administrator" else "Admin"
    profile = {
        "name": request.user.username,
        "role": role_label,
        "employee_id": f"{'AST' if request.user.role == 'administrator' else 'ADM'}-{rng.randint(1001, 9999)}",
        "designation": rng.choice(["Admin Officer", "System Administrator", "Academic Admin"]),
        "department": "Administration",
        "email": f"{request.user.username}@erp.edu",
        "phone": f"+91 9{rng.randint(100000000, 999999999)}",
        "alt_phone": f"+91 8{rng.randint(100000000, 999999999)}",
        "office": f"Admin Block - {rng.randint(101, 310)}",
        "experience": f"{rng.randint(3, 18)} years",
        "joining_date": date(2012 + rng.randint(0, 11), rng.randint(1, 12), rng.randint(1, 28)),
        "employee_type": rng.choice(["Permanent", "Contract"]),
        "shift": rng.choice(["General (9-5)", "Morning", "Evening"]),
        "supervisor": rng.choice(["Registrar", "Dean Academics", "COE"]),
        "permissions_scope": rng.choice(["Full Access", "Restricted Access", "Academic Module Only"]),
        "records_processed_monthly": rng.randint(120, 980),
        "support_tickets_closed": rng.randint(15, 180),
        "system_uptime_responsibility": rng.choice(["Primary", "Secondary", "Audit"]),
        "last_security_review": date(2026, rng.randint(1, 2), rng.randint(1, 27)),
        "last_profile_update": date(2026, rng.randint(1, 2), rng.randint(1, 27)),
    }

    return render(request, "admin/profile.html", {"profile": profile})


@login_required
def admin_course_details(request):
    guard = _admin_guard(request)
    if guard:
        return guard

    message = ""
    entered_id = (request.POST.get("student_id") or request.GET.get("student_id") or "").strip()

    def _seed_courses(student_obj):
        defaults = [
            ("24CS2101", "Data Structures"),
            ("24CS2102", "Operating Systems"),
            ("24CS2103", "Database Management Systems"),
            ("24CS2104", "Computer Networks"),
            ("24CS2105", "Software Engineering"),
        ]
        rng = _rng_for_text(student_obj.user.username, "seed-courses")
        for code, name in defaults:
            StudentCourse.objects.get_or_create(
                student=student_obj,
                course_code=code,
                defaults={
                    "course_name": name,
                    "credits": rng.choice([3, 4]),
                    "faculty_name": str(rng.randint(5000, 5010)),
                    "handout_details": f"{name} Handout v{rng.randint(1, 4)}.{rng.randint(0, 9)}",
                    "syllabus": f"{name}: Unit 1 to Unit 5 with lab/tutorial coverage.",
                },
            )

    if request.method == "POST":
        action = request.POST.get("action", "").strip()
        student_obj = Student.objects.select_related("user").filter(user__username=entered_id).first() if entered_id else None

        if action in ("add_course", "delete_course"):
            if not student_obj:
                message = "Student not found."
            elif action == "add_course":
                course_code = request.POST.get("course_code", "").strip()
                course_name = request.POST.get("course_name", "").strip()
                credits_txt = request.POST.get("credits", "").strip()
                faculty_name = request.POST.get("faculty_name", "").strip()
                handout_details = request.POST.get("handout_details", "").strip()
                syllabus = request.POST.get("syllabus", "").strip()
                if not course_code or not course_name:
                    message = "Course code and course name are required."
                else:
                    StudentCourse.objects.create(
                        student=student_obj,
                        course_code=course_code,
                        course_name=course_name,
                        credits=int(credits_txt) if credits_txt.isdigit() else 3,
                        faculty_name=faculty_name,
                        handout_details=handout_details,
                        syllabus=syllabus,
                    )
                    return redirect(f"{request.path}?student_id={entered_id}")
            elif action == "delete_course":
                course_id = request.POST.get("course_id", "").strip()
                StudentCourse.objects.filter(id=course_id, student=student_obj).delete()
                return redirect(f"{request.path}?student_id={entered_id}")

    student = None
    courses = []
    if entered_id:
        student = Student.objects.select_related("user").filter(user__username=entered_id).first()
        if not student:
            if not message:
                message = f"No student found for ID: {entered_id}"
        else:
            _seed_courses(student)
            courses = StudentCourse.objects.filter(student=student).order_by("course_code", "id")

    context = {
        "message": message,
        "entered_id": entered_id,
        "student": student,
        "courses": courses,
    }
    return render(request, "admin/course_details.html", context)
