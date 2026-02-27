from django.urls import path
from . import views

urlpatterns = [
    path('', views.teacher_list, name='teacher_list'),
    path('student-info/', views.faculty_student_info, name='faculty_student_info'),
    path('attendance/', views.faculty_attendance, name='faculty_attendance'),
    path('course-details/', views.faculty_course_details, name='faculty_course_details'),
    path('internals/', views.faculty_internals, name='faculty_internals'),
    path('timetable/', views.faculty_timetable, name='faculty_timetable'),
    path('profile/', views.faculty_profile, name='faculty_profile'),
]
