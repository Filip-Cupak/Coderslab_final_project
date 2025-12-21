from django.views import View
from django.views.generic.list import ListView
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.contrib.auth.views import PasswordChangeView
from ..models import SCHOOL_CLASS
from ..forms import LoginForm, UserCreationForm, ResetPasswordForm
from django.contrib.auth.models import User, Group
from django.shortcuts import render, redirect
from django.contrib import messages


class UserListView(ListView):
    model = User
    context_object_name = 'user_list'
    template_name = 'user_list.html'


class MyLoginView(View):
    template_name = 'login.html'
    form_class = LoginForm

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {
            'form': form,
            'SCHOOL_CLASS': SCHOOL_CLASS
        })

    def post(self, request):
        form = self.form_class(request.POST)
        error = 'Invalid username or password'
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(username=username, password=password)

            if user is not None:
                login(request, user)

                if (hasattr(user, 'must_change_password') and
                        user.must_change_password):
                    return redirect('reset_password')

                return redirect('homepage')

        return render(request, self.template_name, {
            'form': form,
            'SCHOOL_CLASS': SCHOOL_CLASS,
            'error': error
        })


class MyLogoutView(View):
    template_name = 'real_logout.html'

    def get(self, request):
        logout(request)
        return redirect("login")


class UserRegisterView(View):
    template_name = 'user_register.html'
    form_class = UserCreationForm

    def get(self, request):
        form = self.form_class(user_is_superuser=request.user.is_superuser)
        return render(
            request,
            self.template_name,
            {'form': form, 'SCHOOL_CLASS': SCHOOL_CLASS}
        )

    def post(self, request):
        form = self.form_class(request.POST,
                               user_is_superuser=request.user.is_superuser)

        if form.is_valid():
            username = form.cleaned_data['username']

            if not User.objects.filter(username=username).exists():

                user = User.objects.create_user(
                    username=username,
                    password=form.cleaned_data.get('password1'),
                    email=form.cleaned_data.get('email'),
                    first_name=form.cleaned_data.get('first_name'),
                    last_name=form.cleaned_data.get('last_name')
                )

                role = form.cleaned_data.get('role')
                if role:
                    try:
                        group = Group.objects.get(name=role)
                        user.groups.add(group)
                    except Group.DoesNotExist:
                        pass

                if role == "Admin":
                    user.is_staff = True
                    user.save()

                return redirect("homepage")

        return render(
            request,
            self.template_name,
            {'form': form, 'SCHOOL_CLASS': SCHOOL_CLASS}
        )


@method_decorator(login_required, name='dispatch')
class ResetPasswordView(View):
    template_name = 'reset_password.html'
    form_class = ResetPasswordForm

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            password = form.cleaned_data['password1']
            user = request.user
            user.set_password(password)
            user.save()

            # Vypneme vynucenou změnu
            if hasattr(user, 'student'):
                user.student.must_change_password = False
                user.student.save()
            if hasattr(user, 'lector1'):
                user.lector1.must_change_password = False
                user.lector1.save()
            if hasattr(user, 'lector2'):
                user.lector2.must_change_password = False
                user.lector2.save()

            update_session_auth_hash(request, user)

            # PŘIDEJ TUTO ZPRÁVU
            messages.success(request, "Password successfully changed!")

            return redirect('homepage')

        return render(request, self.template_name, {'form': form})


class AfterLoginView(View):
    def get(self, request):
        if request.user.userprofile.force_password_change:
            return redirect('reset_password')
        return redirect('homepage')


class CustomPasswordChangeView(PasswordChangeView):
    template_name = "registration/password_change_form.html"
    success_url = "/"

    def form_valid(self, form):
        response = super().form_valid(form)
        profile = self.request.user.userprofile
        profile.force_password_change = False
        profile.save()
        return response
