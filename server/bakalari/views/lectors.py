from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth.models import User, Group
from django.contrib.auth.mixins import LoginRequiredMixin
from ..models import Lector1, Lector2, SCHOOL_CLASS, Schedule
from ..forms import AddLector1Form, AddLector2Form
from ..mixins import RoleRequiredMixin
from django.utils.crypto import get_random_string
from .generate_users import generate_unique_username

SCHOOL_CLASS_DICT = dict(SCHOOL_CLASS)

def get_class_name(class_id):
    """Vrátí název třídy podle ID, např. 16 → '9.A.'"""
    return SCHOOL_CLASS_DICT.get(class_id, f"Třída {class_id}")


class LectorsView(LoginRequiredMixin, View):

    def get(self, request):
        lectors1 = Lector1.objects.all()
        lectors2 = Lector2.objects.all()
        allowed = request.user.is_staff

        return render(request, 'lectorers.html', {'lectors1': lectors1,
                                                  'lectors2': lectors2,
                                                  'SCHOOL_CLASS': SCHOOL_CLASS,
                                                  'allowed': allowed})


class LectorDetailView(LoginRequiredMixin, View):
    template_name = "lectorer.html"

    def get(self, request, pk):
        lector = get_object_or_404(Lector1, pk=pk)
        readonly = not request.user.is_staff
        context = {
            "lector1": lector,
            "class_name": lector.get_school_class_display(),  # pokud chceš
            "SCHOOL_CLASS": SCHOOL_CLASS,
            "readonly": readonly,
        }

        return render(request, self.template_name, context)


# class Lector2DetailView(LoginRequiredMixin, View):
#     def get(self, request, pk):
#         lector2 = get_object_or_404(Lector2, pk=pk)
#
#         subjects = lector2.school_subjects.all()
#
#         subject_classes = {}
#         for subject in subjects:
#             schedules = Schedule.objects.filter(subject=subject)
#             classes = {dict(SCHOOL_CLASS).get(s.school_class, f"Class {s.school_class}") for s in schedules}
#             subject_classes[subject] = sorted(classes)
#
#         return render(request, "lector2.html", {
#             "lector2": lector2,
#             "subject_classes": subject_classes,
#             "readonly": not request.user.is_staff,
#             "SCHOOL_CLASS": SCHOOL_CLASS,
#         })

class Lector2DetailView(LoginRequiredMixin, View):
    def get(self, request, pk):
        lector2 = get_object_or_404(Lector2, pk=pk)

        # 1. Předměty, které učitel má přiřazené (může vyučovat)
        assigned_subjects = lector2.school_subjects.all()

        # 2. NOVÉ: Třídy, kde tento učitel REÁLNĚ vyučuje (podle rozvrhu)
        taught_schedules = Schedule.objects.filter(teacher=lector2).select_related('subject')

        # Skupinový slovník: předmět → seznam tříd, kde ho tento učitel učí
        subject_classes = {}
        for schedule in taught_schedules:
            subject = schedule.subject
            class_name = get_class_name(schedule.school_class)  # nebo dict(SCHOOL_CLASS).get(...)

            if subject not in subject_classes:
                subject_classes[subject] = set()
            subject_classes[subject].add(class_name)

        # Převedeme sety na seřazené listy
        for subject in subject_classes:
            subject_classes[subject] = sorted(subject_classes[subject])

        return render(request, "lector2.html", {
            "lector2": lector2,
            "assigned_subjects": assigned_subjects,     # předměty, které může vyučovat
            "subject_classes": subject_classes,          # třídy, kde reálně vyučuje
            "readonly": not request.user.is_staff,
            "SCHOOL_CLASS": SCHOOL_CLASS,
        })

class AddLector1View(LoginRequiredMixin, RoleRequiredMixin, View):
    allowed_roles = ['admin']

    def get(self, request):
        form = AddLector1Form()
        return render(
            request,
            'add_lectorer1.html',
            {'form': form, 'SCHOOL_CLASS': SCHOOL_CLASS}
        )

    def post(self, request):
        form = AddLector1Form(request.POST)
        if form.is_valid():
            lector = form.save(commit=False)

            username = generate_unique_username(lector.first_name,
                                                lector.last_name)
            password = get_random_string(10)

            user = User.objects.create_user(
                username=username,
                password=password,
                first_name=lector.first_name,
                last_name=lector.last_name,
                email=lector.email,
            )

            group, _ = Group.objects.get_or_create(name="Teacher")
            user.groups.add(group)
            lector.user = user
            lector.must_change_password = True
            lector.save()
            user.email_user(
                subject="Your account details",
                message=f"Username: {username}\nPassword: {password}"
            )

            return redirect("lectors")

        return render(
            request,
            'add_lectorer1.html',
            {'form': form, 'SCHOOL_CLASS': SCHOOL_CLASS}
        )


class AddLector2View(LoginRequiredMixin, RoleRequiredMixin, View):
    allowed_roles = ['admin']

    def get(self, request):
        form = AddLector2Form()
        return render(
            request,
            'add_lector2.html',
            {'form': form, 'SCHOOL_CLASS': SCHOOL_CLASS}
        )

    def post(self, request):
        form = AddLector2Form(request.POST)
        if form.is_valid():
            lector = form.save(commit=False)
            username = generate_unique_username(lector.first_name,
                                                lector.last_name)
            password = get_random_string(10)

            user = User.objects.create_user(
                username=username,
                password=password,
                first_name=lector.first_name,
                last_name=lector.last_name,
                email=lector.email,
            )

            group, _ = Group.objects.get_or_create(name="Teacher")
            user.groups.add(group)
            lector.user = user
            lector.must_change_password = True
            lector.save()
            form.save_m2m()
            user.email_user(
                subject="Your account details",
                message=f"Username: {username}\nPassword: {password}"
            )

            return redirect("lectors")

        return render(
            request,
            'add_lector2.html',
            {'form': form, 'SCHOOL_CLASS': SCHOOL_CLASS}
        )


@require_POST
def delete_lector1(request, pk):
    lector1 = get_object_or_404(Lector1, pk=pk)
    lector1.delete()

    return redirect("lectors")


@require_POST
def delete_lector2(request, pk):
    lector2 = get_object_or_404(Lector2, pk=pk)
    lector2.delete()

    return redirect("lectors")


def get_teachers_for_class(school_class):
    return Lector2.objects.filter(
        subjects__schedule__school_class=school_class
    ).distinct()
