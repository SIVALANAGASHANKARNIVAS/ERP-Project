from django.urls import path
from . import views


urlpatterns = [
    path('attendance/', views.attendance_list, name='attendance_list'),
    path('grades/', views.grade_list, name='grade_list'),
    path('timetable/', views.timetable_list, name='timetable_list'),


]