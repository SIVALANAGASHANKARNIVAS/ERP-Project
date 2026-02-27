from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Attendance, Grade, Timetable

from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from students.models import Student

from django.shortcuts import render

@login_required
def attendance_list(request):
    attendance = Attendance.objects.all()
    return render(request, 'academics/attendance_list.html', {'attendance': attendance})

@login_required
def grade_list(request):
    grades = Grade.objects.all()
    return render(request, 'academics/grade_list.html', {'grades': grades})

@login_required
def timetable_list(request):
    timetable = Timetable.objects.all()
    return render(request, 'academics/timetable_list.html', {'timetable': timetable})
