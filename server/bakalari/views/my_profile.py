from django.views import View
from django.shortcuts import render, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from ..models import Student, SchoolSubject, SCHOOL_CLASS, Lector1, Lector2


class MyProfileView(LoginRequiredMixin, View):

    def get(self, request):

        student = Student.objects.filter(user=request.user).first()
        lector1 = Lector1.objects.filter(user=request.user).first()
        lector2 = Lector2.objects.filter(user=request.user).first()

        if student:
            return render(
                request,
                "student.html",
                {
                    "student": student,
                    "class_name": SCHOOL_CLASS[student.school_class][1],
                    "readonly": True,
                    "subjects": SchoolSubject.objects.all(),
                    "SCHOOL_CLASS": SCHOOL_CLASS,
                }
            )

        if lector1:
            return redirect("lector_detail", pk=lector1.pk)

        if lector2:
            return redirect("lector2_detail", pk=lector2.pk)

        return redirect("homepage")
