from django.db import models
from students.models import Student
from teachers.models import Teacher


class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    date = models.DateField()
    status = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.student.user.username} - {self.date}"


class Grade(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.CharField(max_length=100)
    marks = models.IntegerField()

    def __str__(self):
        return f"{self.student.user.username} - {self.subject}"


class Timetable(models.Model):
    subject = models.CharField(max_length=100)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    day = models.CharField(max_length=20)
    time = models.TimeField()

    def __str__(self):
        return f"{self.subject} - {self.day}"


class StudentCourse(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    course_code = models.CharField(max_length=20)
    course_name = models.CharField(max_length=120)
    credits = models.IntegerField(default=3)
    faculty_name = models.CharField(max_length=120, blank=True)
    handout_details = models.CharField(max_length=200, blank=True)
    syllabus = models.TextField(blank=True)

    def __str__(self):
        return f"{self.student.user.username} - {self.course_code}"


