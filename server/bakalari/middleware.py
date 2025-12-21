# bakalari/middleware.py

from django.shortcuts import redirect
from django.urls import reverse, NoReverseMatch
# bakalari/middleware.py

from django.shortcuts import redirect
from django.urls import reverse

class ForcePasswordChangeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.user.is_authenticated:
            return self.get_response(request)

        # Povolené URL při nutné změně hesla
        change_password_url = reverse('reset_password')  # ← tvůj správný název URL!
        logout_url = reverse('login')

        # Pokud je uživatel na stránce změny hesla nebo logout, necháme projít
        if request.path_info == change_password_url or request.path_info == logout_url:
            return self.get_response(request)

        # Zkontrolujeme, zda má uživatel nutnou změnu hesla
        must_change = False
        if hasattr(request.user, 'student') and request.user.student.must_change_password:
            must_change = True
        elif hasattr(request.user, 'lector1') and request.user.lector1.must_change_password:
            must_change = True
        elif hasattr(request.user, 'lector2') and request.user.lector2.must_change_password:
            must_change = True

        if must_change:
            return redirect('reset_password')  # přesměrování

        return self.get_response(request)



class UserRoleMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user

        # výchozí role
        request.role = "anonymous"

        if user.is_authenticated:
            if user.is_staff:
                request.role = "admin"
            elif user.groups.filter(name="Teacher").exists():
                request.role = "teacher"
            elif user.groups.filter(name="Student").exists():
                request.role = "student"

        response = self.get_response(request)
        return response
