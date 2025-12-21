from django.shortcuts import redirect

class RoleRequiredMixin:
    allowed_roles = []

    def dispatch(self, request, *args, **kwargs):
        if request.role not in self.allowed_roles:
            return redirect("login")
        return super().dispatch(request, *args, **kwargs)
