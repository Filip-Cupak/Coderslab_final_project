from django.contrib.auth.models import User, Group
from django.utils.crypto import get_random_string
from django.core.mail import send_mail
from django.conf import settings


def generate_unique_username(first_name, last_name):
    base = (first_name[:3] + last_name[:3]).lower()
    username = base
    counter = 1

    while User.objects.filter(username=username).exists():
        username = f"{base}{counter}"
        counter += 1

    return username


def create_user_and_send_email(
    *,
    email,
    first_name,
    last_name,
    group_name=None
):
    password = get_random_string(10)

    user = User.objects.create_user(
        username=generate_unique_username(first_name, last_name),
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
    )

    if group_name:
        group, _ = Group.objects.get_or_create(name=group_name)
        user.groups.add(group)

    send_mail(
        subject="Access to school system",
        message=(
            f"Hi {first_name},\n\n"
            f"Login informations:\n"
            f"User name: {username}\n"
            f"Password: {password}\n\n"
            f"You must change your password the first time you log in."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        fail_silently=False,
    )

    return user
