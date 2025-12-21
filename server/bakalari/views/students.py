from django.views.decorators.http import require_POST
from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.contrib.auth.mixins import LoginRequiredMixin
from ..mixins import RoleRequiredMixin
from .generate_users import generate_unique_username
from django.utils.crypto import get_random_string
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from ..models import SCHOOL_CLASS, Student, SchoolSubject
from ..forms import AddGradeForm, AddStudentForm


class AddGrades(LoginRequiredMixin, RoleRequiredMixin, View):
    allowed_roles = ("teacher", "admin")

    def get(self, request):
        form = AddGradeForm()
        return render(
            request,
            'add_grades.html',
            {
                'form': form,
                'SCHOOL_CLASS': SCHOOL_CLASS,
            }
        )


class StudentView(LoginRequiredMixin, View):

    def get(self, request, student_id):
        student = get_object_or_404(Student, id=student_id)

        # Ochrana: student smí vidět jen svůj profil
        # if hasattr(request, 'role') and request.role == "student" and student.user != request.user:
        if student.user and student.user != request.user and not request.user.is_staff:
            return HttpResponseForbidden("Access denied")

        # Získáme všechny distinct předměty, které se ve třídě tohoto studenta vyučují
        subjects_in_class = SchoolSubject.objects.filter(
            schedules__school_class=student.school_class
        ).distinct().order_by('name')  # nebo podle pořadí, jak chceš

        context = {
            "student": student,
            "class_name": SCHOOL_CLASS[int(student.school_class)][1],
            "subjects": subjects_in_class,  # ← teď jen relevantní předměty
            "SCHOOL_CLASS": SCHOOL_CLASS,
        }

        return render(request, "student.html", context)


class AddStudentView(LoginRequiredMixin, RoleRequiredMixin, View):
    allowed_roles = ['admin']

    def get(self, request):
        form = AddStudentForm()
        return render(request, 'student_search.html', {'form': form})

    def post(self, request):
        form = AddStudentForm(request.POST)

        if form.is_valid():
            student = form.save(commit=False)

            email = student.email
            if not email:
                form.add_error("email", "Email je povinný")
                return render(request, 'student_search.html',
                              {'form': form})

            username = generate_unique_username(student.first_name,
                                                student.last_name)
            password = get_random_string(10)

            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )

            student.user = user
            student.must_change_password = True
            student.save()

            # 🔹 email s heslem
            send_mail(
                subject="Access to school system",
                message=(
                    f"Hi {student.first_name},\n\n"
                    f"Login information:\n"
                    f"User name: {username}\n"
                    f"Password: {password}\n\n"
                    f"You must change your password the first time you log in."
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )

            return redirect("students-table")

        return render(request, 'student_search.html',
                      {'form': form})


class students_table(LoginRequiredMixin, View):

    def get(self, request):
        class_codes = [code for code, label in SCHOOL_CLASS]
        class_labels = {code: label for code, label in SCHOOL_CLASS}
        students_by_class = {
            class_code: list(Student.objects.filter(school_class=class_code))
            for class_code in class_codes
        }

        max_len = max(len(students) for students in students_by_class.values())
        rows = []
        for i in range(max_len):
            row = []
            for class_code in class_codes:
                s = students_by_class[class_code]
                row.append(s[i] if i < len(s) else "")
            rows.append(row)

        context = {
            "class_codes": class_codes,
            "class_labels": class_labels,
            "rows": rows,
            "SCHOOL_CLASS": SCHOOL_CLASS

        }
        return render(request, "students_table.html", context)


@require_POST
def delete_student(request, pk):
    if request.user.is_authenticated and request.user.is_staff:
        student = get_object_or_404(Student, pk=pk)
        student.delete()

        return redirect("students-table")

    return redirect('login')
