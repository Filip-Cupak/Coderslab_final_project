from django.urls import path
from .views import (Homepage, classes, LectorsView, MyLoginView, MyLogoutView, UserRegisterView,
                    StudentView, SubjectView, AddStudentView, delete_student, SchoolClassView, AddGrades,
                    students_table, UserListView, AddLector1View, AddLector2View,
                    LectorDetailView, Lector2DetailView, delete_lector1, delete_lector2,
                    ScheduleView, ResetPasswordView, MyProfileView, CustomPasswordChangeView)

urlpatterns = [

    path('', Homepage.as_view(), name='homepage'),

    # STUDENTS

    path('student/<int:student_id>/', StudentView.as_view(), name="student"),
    path('grades/<int:student_id>/<int:subject_id>/', SubjectView.as_view(), name="subject"),
    path('add_student/', AddStudentView.as_view(), name="add-student"),
    path('add_grades/', AddGrades.as_view(), name="add-grades"),
    path('students/', SchoolClassView.as_view(), name='students'),
    path('students_table/', students_table.as_view(), name='students-table'),
    path("student/<int:pk>/delete/", delete_student, name="delete-student"),

    # LECTORS

    path('lectors/', LectorsView.as_view(), name='lectors'),
    path('add_lector1/', AddLector1View.as_view(), name="add-lector1"),
    path('add_lector2/', AddLector2View.as_view(), name="add-lector2"),
    path("lector1/<int:pk>/", LectorDetailView.as_view(), name="lector_detail"),
    path("lector2/<int:pk>/", Lector2DetailView.as_view(), name="lector2_detail"),
    path("lector1/<int:pk>/delete/", delete_lector1, name="delete-lector"),
    path("lector2/<int:pk>/delete/", delete_lector2, name="delete-lector2"),

    # CLASS

    path('classes/', classes, name='classes'),
    path('class/<class_id>/', SchoolClassView.as_view(), name="school-class"),
    path("schedule/<str:class_name>/", ScheduleView.as_view(), name="schedule"),


    # AUTHENTICATION

    path('login/', MyLoginView.as_view(), name='login'),
    path('list_users/', UserListView.as_view(), name="user_list"),
    path('real-logout/', MyLogoutView.as_view(), name="real_logout"),
    path("add_user/", UserRegisterView.as_view(), name="add_user"),
    path('my-profile/', MyProfileView.as_view(), name='my-profile'),
    path("password-change/", CustomPasswordChangeView.as_view(), name="password_change"),
    path('reset_password/', ResetPasswordView.as_view(), name='reset_password'),

    ]
