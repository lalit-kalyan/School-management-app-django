from datetime import time
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.academics.models import Class, Section, Subject
from apps.teachers.models import Teacher
from apps.timetable.models import Timetable

PERIOD_SLOTS = [
    (1, time(8, 30), time(9, 15)),
    (2, time(9, 15), time(10, 0)),
    (3, time(10, 0), time(10, 45)),
    (4, time(11, 0), time(11, 45)),
    (5, time(11, 45), time(12, 30)),
    (6, time(12, 30), time(13, 15)),
]

DAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']

CORE_SUBJECTS = [
    ('English', 'ENG'),
    ('Math', 'MTH'),
    ('Science', 'SCI'),
    ('Social Science', 'SST'),
    ('Hindi', 'HIN'),
    ('Computer Science', 'CS'),
]


class Command(BaseCommand):
    help = 'Populate a conflict-free weekly timetable for all classes and sections.'

    @transaction.atomic
    def handle(self, *args, **options):
        classes = list(Class.objects.order_by('id'))
        sections = list(Section.objects.select_related('class_name').order_by('class_name_id', 'name'))
        if not classes or not sections:
            self.stdout.write(self.style.WARNING('No classes or sections found.'))
            return

        # Ensure a canonical set of core subjects linked to all classes
        subjects = []
        for name, code in CORE_SUBJECTS:
            subj = Subject.objects.filter(name__iexact=name).order_by('id').first()
            if not subj:
                subj = Subject.objects.create(name=name, code=code)
            elif not subj.code:
                subj.code = code
                subj.save(update_fields=['code'])
            subj.classes.add(*classes)
            subjects.append(subj)

        teachers = list(
            Teacher.objects.filter(is_active=True)
            .prefetch_related('subjects', 'classes')
            .order_by('id')
        )

        # Assign at least one subject and classes to teachers who currently have none
        for idx, teacher in enumerate(teachers):
            if not teacher.subjects.exists():
                primary = subjects[idx % len(subjects)]
                secondary = subjects[(idx + 1) % len(subjects)]
                teacher.subjects.add(primary, secondary)
            if not teacher.classes.exists():
                assigned_classes = [classes[(idx + offset) % len(classes)] for offset in range(min(3, len(classes)))]
                teacher.classes.add(*assigned_classes)

        # Track already booked teachers per (day, period_number) to prevent clashes
        booked = set(
            Timetable.objects.exclude(teacher__isnull=True).values_list(
                'day', 'period_number', 'teacher_id'
            )
        )
        existing_keys = set(
            Timetable.objects.values_list('section_id', 'day', 'period_number')
        )

        teachers_by_subject = {}
        for subj in subjects:
            eligible = [t for t in teachers if subj in t.subjects.all()]
            teachers_by_subject[subj.id] = eligible or teachers

        created_count = 0
        to_create = []

        for sec_idx, section in enumerate(sections):
            for day_idx, day in enumerate(DAYS):
                for period_idx, (period_num, start_t, end_t) in enumerate(PERIOD_SLOTS):
                    if (section.id, day, period_num) in existing_keys:
                        continue

                    subj = subjects[(sec_idx + day_idx + period_idx) % len(subjects)]
                    candidates = teachers_by_subject.get(subj.id, teachers)

                    chosen_teacher = None
                    if candidates:
                        offset = (sec_idx + day_idx + period_idx) % len(candidates)
                        ordered = candidates[offset:] + candidates[:offset]
                        for cand in ordered:
                            if (day, period_num, cand.id) not in booked:
                                chosen_teacher = cand
                                break
                        if chosen_teacher is None:
                            for cand in teachers:
                                if (day, period_num, cand.id) not in booked:
                                    chosen_teacher = cand
                                    break

                    if chosen_teacher is not None:
                        booked.add((day, period_num, chosen_teacher.id))

                    to_create.append(
                        Timetable(
                            section=section,
                            day=day,
                            period_number=period_num,
                            start_time=start_t,
                            end_time=end_t,
                            subject=subj,
                            teacher=chosen_teacher,
                        )
                    )
                    created_count += 1

        Timetable.objects.bulk_create(to_create)
        self.stdout.write(
            self.style.SUCCESS(
                f'Created {created_count} timetable entries across {len(sections)} sections ({len(classes)} classes).'
            )
        )
