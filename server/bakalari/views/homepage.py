from django.views import View
from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from ..models import SCHOOL_CLASS


class Homepage(LoginRequiredMixin, View):

    def get(self, request):
        return render(request, 'homepage.html', {'SCHOOL_CLASS': SCHOOL_CLASS})
