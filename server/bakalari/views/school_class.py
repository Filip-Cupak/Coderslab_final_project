import json
from django.views.generic import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect
from ..models import (Schedule, SchoolSubject, Lector1,
                      Lector2, Student, SCHOOL_CLASS)

SCHOOL_CLASS_DICT = dict(SCHOOL_CLASS)


def get_class_name(class_id):
    try:
        return SCHOOL_CLASS_DICT[int(class_id)]
    except (KeyError, ValueError):
        return f"Třída {class_id}"


def classes(request):
    if request.user.is_authenticated:
        return render(request, 'classes.html',
                      {'SCHOOL_CLASS': SCHOOL_CLASS})
    return redirect('login')


class SchoolClassView(LoginRequiredMixin, View):
    def get(self, request, class_id):

        class_code = int(class_id)

        lectors = Lector1.objects.filter(school_class=class_code)
        students = Student.objects.filter(school_class=class_code)

        teacher_ids = Schedule.objects.filter(
            school_class=class_code,
            teacher__isnull=False
        ).values_list("teacher_id", flat=True)

        teachers = Lector2.objects.filter(id__in=teacher_ids)

        class_name = dict(SCHOOL_CLASS)[class_code]

        return render(request, "class.html", {
            "lectors": lectors,
            "teachers": teachers,
            "students": students,
            "class_code": class_code,
            "class_name": class_name,
            "SCHOOL_CLASS": SCHOOL_CLASS,
        })


def teacher_conflict(subject, day, hour, school_class):

    return Schedule.objects.filter(
        school_class=school_class,
        day=day,
        hour=hour,
        teacher=subject.teacher
    ).exists()


class ScheduleView(LoginRequiredMixin, View):
    DAYS = ["Po", "Út", "St", "Čt", "Pá"]
    HOURS = range(1, 8)

    def _get_subject_teachers_json(self):
        """Vrátí data učitelů pro každý předmět jako dict pro JS"""
        subjects = SchoolSubject.objects.prefetch_related("teachers").all()
        data = {}
        for subject in subjects:
            data[subject.id] = [
                {"id": teacher.id, "name": f"{teacher.first_name} {teacher.last_name}".strip()}
                for teacher in subject.teachers.all()
            ]
        return data

    def _build_rows(self, school_class):
        schedule_cells = (Schedule.objects.filter(school_class=school_class)
                          .select_related("subject", "teacher"))
        cell_map = {(cell.day, cell.hour): cell for cell in schedule_cells}

        rows = []
        for day_index, day in enumerate(self.DAYS):
            row = []
            for hour in self.HOURS:
                row.append(cell_map.get((day_index, hour)))
            rows.append((day, row))
        return rows

    def get(self, request, class_name):
        school_class = int(class_name)

        for day_index, _ in enumerate(self.DAYS):
            for hour in self.HOURS:
                Schedule.objects.get_or_create(
                    school_class=school_class,
                    day=day_index,
                    hour=hour
                )

        subjects = SchoolSubject.objects.prefetch_related("teachers").all()

        subject_teachers_data = {
            subject.id: [{"id": t.id, "name": t.name}
                         for t in subject.teachers.all()]
            for subject in subjects
        }

        context = {
            "hours": self.HOURS,
            "rows": self._build_rows(school_class),
            "readonly": not request.user.is_staff,
            "subjects": subjects,
            "class_name": SCHOOL_CLASS[school_class][1],
            "SCHOOL_CLASS": SCHOOL_CLASS,
            "subject_teachers_json": json.dumps(subject_teachers_data),
        }
        return render(request, "schedule.html", context)

    def post(self, request, class_name):
        if not request.user.is_staff:
            return redirect("schedule", class_name=class_name)

        school_class = int(class_name)
        conflicts = []

        for day_index in range(len(self.DAYS)):
            for hour_index in range(len(self.HOURS)):
                cell_id_name = f"cell_id_{day_index}_{hour_index}"
                subject_name = f"subject_{day_index}_{hour_index}"
                teacher_name = f"teacher_{day_index}_{hour_index}"

                cell_id = request.POST.get(cell_id_name)
                if not cell_id:
                    continue

                cell = Schedule.objects.get(id=cell_id)

                subject_id = request.POST.get(subject_name) or None
                teacher_id = request.POST.get(teacher_name) or None

                subject = None
                if subject_id:
                    subject = SchoolSubject.objects.get(id=subject_id)

                teacher = None
                if subject and teacher_id:
                    teacher = Lector2.objects.filter(
                        id=teacher_id,
                        school_subjects=subject
                    ).first()

                    if teacher and self.teacher_conflict(teacher, cell.day, cell.hour, cell.school_class):
                        conflicts.append({
                            "day": self.DAYS[cell.day],
                            "hour": cell.hour,
                            "subject": subject.name if subject else "—",
                            "teacher": teacher.first_name + " " + teacher.last_name,
                        })

                cell.subject = subject
                cell.teacher = teacher
                cell.save()

        return render(request, "schedule.html", {
            "hours": self.HOURS,
            "rows": self._build_rows(school_class),
            "readonly": not request.user.is_staff,
            "subjects": SchoolSubject.objects.prefetch_related("teachers").all(),
            "class_name": get_class_name(school_class),
            "SCHOOL_CLASS": SCHOOL_CLASS,
            "conflicts": conflicts,
            "subject_teachers_json": json.dumps(self._get_subject_teachers_json()),
        })

    def teacher_conflict(self, teacher, day, hour, current_school_class):
        if not teacher:
            return False
        return (Schedule.objects
                .exclude(school_class=current_school_class)
                .filter(teacher=teacher,
                        day=day,
                        hour=hour
                        ).exists())
