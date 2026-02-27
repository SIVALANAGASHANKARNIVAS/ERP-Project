from django.urls import path
from . import views

urlpatterns = [
    path('', views.student_list, name='student_list'),
    path('hostel-information/', views.hostel_information, name='hostel_information'),
    path('cgpa/', views.cgpa_overview, name='cgpa_overview'),
    path('exam-session/', views.exam_session, name='exam_session'),
    path('course-details/', views.student_course_details, name='student_course_details'),
    path('fee-payments/', views.fee_payments, name='fee_payments'),
    path('profile/', views.student_profile, name='student_profile'),
    path('timetable/', views.student_timetable, name='student_timetable'),
]
