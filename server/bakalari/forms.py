from random import choices
from django import forms
from django.forms import HiddenInput
from .models import SCHOOL_CLASS, Student, Lector1, SchoolSubject, Lector2, Schedule, StudentGrades
from .validators import validate_birth_year
                         # , validate_even
from django.core.validators import EmailValidator, URLValidator
#from django.contrib.auth.forms import UserCreationForm


"""class AddStudentForm(forms.Form):
    first_name = forms.CharField(label='first name', initial="administrator", max_length=100)
    last_name = forms.CharField(label='last name', max_length=100)
    year_of_birth = forms.IntegerField(label='year_of_birt', validators=[validate_birth_year])
    school_class = forms.TypedChoiceField(label="class", widget=forms.RadioSelect, choices=SCHOOL_CLASS)
    message = forms.CharField(widget=forms.Textarea)
    message2 = forms.CharField(widget=forms.PasswordInput)
"""

class AddStudentForm(forms.ModelForm):
    year_of_birth = forms.IntegerField(label='year_of_birt', validators=[validate_birth_year])
    class Meta:
        model = Student
        exclude = ['user', 'grades', 'must_change_password']


class AddGradeForm(forms.ModelForm):
    class Meta:
        model = StudentGrades
        fields = ["grade"]

class AddLector1Form(forms.ModelForm):
    class Meta:
        model = Lector1
        exclude = ['user', 'must_change_password']
        template = 'add_lectorer1.html'

from django import forms
from .models import Lector2, SchoolSubject

class AddLector2Form(forms.ModelForm):
    # checkboxy pro výběr předmětů
    school_subjects = forms.ModelMultipleChoiceField(
        queryset=SchoolSubject.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=True,  # alespoň jeden předmět
        label="Subjects"
    )

    class Meta:
        model = Lector2
        fields = ['first_name', 'last_name', 'email', 'year_of_birth', 'school_subjects']

#
# class AddLector2Form(forms.ModelForm):
#     class Meta:
#         model = Lector2
#         exclude = ['user', 'must_change_password']
#         template = 'add_lector2.html'


class UserForm(forms.Form):
    first_name = forms.CharField(label='first name', max_length=100)
    last_name = forms.CharField(label='last name', max_length=100)
    email = forms.CharField(validators=[EmailValidator()])
    favorite_web = forms.CharField(validators=[URLValidator()], label='favicon', max_length=100)


class LoginForm(forms.Form):
    username = forms.CharField(label='username', max_length=100)
    password = forms.CharField(label='password', max_length=100,
                               widget=forms.PasswordInput(attrs={'placeholder': 'password'}))


class AdminUserCreationForm(forms.Form):
    email = forms.EmailField(label='Email')
    first_name = forms.CharField(label='Jméno', max_length=100)
    last_name = forms.CharField(label='Příjmení', max_length=100)
    role = forms.ChoiceField(
        choices=[
            ('student', 'Student'),
            ('lector1', 'Učitel – jedna třída'),
            ('lector2', 'Učitel – více předmětů'),
        ],
        label='Role'
    )
    school_class = forms.ChoiceField(
        choices=SCHOOL_CLASS,
        required=False,
        label='Třída (pouze pro studenty a Lector1)'
    )
    # Další pole podle potřeby (year_of_birth atd.)

    # ŽÁDNÝ clean() s password1/password2 – heslo se generuje automaticky


class UserCreationForm(forms.Form):
    username = forms.CharField(label='username', max_length=100)
    password1 = forms.CharField(
        label='password',
        max_length=100,
        widget=forms.PasswordInput(attrs={'placeholder': 'password'})
    )
    password2 = forms.CharField(
        label='password confirmation',
        max_length=100,
        widget=forms.PasswordInput(attrs={'placeholder': 'password'})
    )
    email = forms.CharField(
        label='email',
        max_length=100,
        validators=[EmailValidator()]
    )
    first_name = forms.CharField(label='first name', max_length=100)
    last_name = forms.CharField(label='last name', max_length=100)

    ROLE_CHOICES = (
        ('Student', 'Student'),
        ('Teacher', 'Teacher'),
        ('Admin', 'Admin'),
    )

    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        label='User role'
    )

    def __init__(self, *args, **kwargs):
        user_is_superuser = kwargs.pop('user_is_superuser', False)
        super().__init__(*args, **kwargs)
        if not user_is_superuser:
            # běžní uživatelé nemohou vybrat Admin
            self.fields['role'].choices = [
                ('Student', 'Student'),
                ('Teacher', 'Teacher'),
            ]


    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data['password1']
        password2 = cleaned_data['password2']
        if password1 != password2:
            raise forms.ValidationError("Passwords don't match")

        return cleaned_data


class ResetPasswordForm(forms.Form):
    password1 = forms.CharField(
        label="New password",
        widget=forms.PasswordInput(attrs={'placeholder': 'New password'})
    )
    password2 = forms.CharField(
        label="Confirm new password",
        widget=forms.PasswordInput(attrs={'placeholder': 'Confirm new password'})
    )

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')

        if p1 != p2:
            raise forms.ValidationError("Passwords do not match!")

        return cleaned_data


# class ResetPasswordForm(forms.Form):
#     password1 = forms.CharField(label='password', max_length=100,
#                                widget=forms.PasswordInput(attrs={'placeholder': 'password'}))
#     password2 = forms.CharField(label='password', max_length=100,
#                                 widget=forms.PasswordInput(attrs={'placeholder': 'password'}))
#
#     def clean(self):
#         cleaned_data = super().clean()
#         password1 = cleaned_data['password1']
#         password2 = cleaned_data['password2']
#         if password1 != password2:
#             raise forms.ValidationError("Passwords don't match")

        # return cleaned_data


class SubjectChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return obj.name


class ScheduleCellForm(forms.ModelForm):
    class Meta:
        model = Schedule
        fields = ['subject']


