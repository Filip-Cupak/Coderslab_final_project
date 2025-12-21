from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.contrib.auth.mixins import LoginRequiredMixin
from ..models import Student, StudentGrades, SchoolSubject, SCHOOL_CLASS
from ..forms import AddGradeForm


class SubjectView(LoginRequiredMixin, View):

    def get(self, request, student_id, subject_id):
        if not request.user.is_authenticated:
            return redirect("login")

        student = get_object_or_404(Student, id=student_id)
        subject = get_object_or_404(SchoolSubject, id=subject_id)
        is_teacher = request.user.groups.filter(name="Teacher").exists()
        is_admin = request.user.is_staff
        is_student = request.user.groups.filter(name="Student").exists()

        if is_student and student.user != request.user:
            return HttpResponseForbidden("Access denied")

        grades_qs = StudentGrades.objects.filter(
            student=student,
            school_subject=subject
        )

        grades_values = [g.get_grade_display() for g in grades_qs]
        num_grades = [g.grade for g in grades_qs]
        avg_grade = sum(num_grades) / len(num_grades) if num_grades else 0

        readonly = not (is_teacher or is_admin)

        form = AddGradeForm() if not readonly else None

        return render(
            request,
            "grades.html",
            {
                "student": student,
                "subject": subject,
                "grades": grades_values,
                "avg_grade": avg_grade,
                "class_name": SCHOOL_CLASS[int(student.school_class)][1],
                "readonly": readonly,
                "form": form,
                "SCHOOL_CLASS": SCHOOL_CLASS,
            }
        )

    def post(self, request, student_id, subject_id):
        if not request.user.is_authenticated:
            return redirect("login")

        if not (
            request.user.groups.filter(name="Teacher").exists()
            or request.user.is_staff
        ):
            return HttpResponseForbidden("Access denied")

        student = get_object_or_404(Student, id=student_id)
        subject = get_object_or_404(SchoolSubject, id=subject_id)

        form = AddGradeForm(request.POST)
        if form.is_valid():
            grade = form.save(commit=False)
            grade.student = student
            grade.school_subject = subject
            grade.save()

        return redirect("subject",
                        student_id=student.id, subject_id=subject.id)
