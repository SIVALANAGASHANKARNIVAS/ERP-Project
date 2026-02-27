"""
URL configuration for erp_system project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.views import LogoutView
from accounts.views import (
    RoleLoginView,
    admin_attendance_lookup,
    admin_course_details,
    admin_payments_info,
    admin_profile,
    admin_student_info,
    admin_teacher_info,
    dashboard,
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # Authentication
    path('login/', RoleLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),

    # Dashboard
    path('', dashboard, name='home'),
    path('admin-panel/student-info/', admin_student_info, name='admin_student_info'),
    path('admin-panel/teacher-info/', admin_teacher_info, name='admin_teacher_info'),
    path('admin-panel/payments-info/', admin_payments_info, name='admin_payments_info'),
    path('admin-panel/attendance/', admin_attendance_lookup, name='admin_attendance_lookup'),
    path('admin-panel/course-details/', admin_course_details, name='admin_course_details'),
    path('admin-panel/profile/', admin_profile, name='admin_profile'),

    # App URLs
    path('students/', include('students.urls')),
    path('teachers/', include('teachers.urls')),
    path('academics/', include('academics.urls')),

]
