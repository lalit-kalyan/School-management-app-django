from datetime import date, datetime

import openpyxl
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.hashers import make_password
from django.shortcuts import get_object_or_404, redirect, render

from apps.academics.models import Class, Section
from apps.accounts.permissions import is_admin
from apps.attendance.models import Attendance
from apps.fees.models import FeePayment
from .forms import StudentForm
from .models import Student

User = get_user_model()


def _parse_excel_date(value, fallback):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str) and value.strip():
        return datetime.strptime(value.strip(), '%Y-%m-%d').date()
    return fallback


@login_required
@user_passes_test(is_admin)
def student_list(request):
    """List all students for admins."""
    students = Student.objects.select_related('user', 'current_class', 'section').all()
    return render(request, 'students/student_list.html', {'students': students})


@login_required
@user_passes_test(is_admin)
def student_add(request):
    """Create a student profile."""
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student added successfully.')
            return redirect('student_list')
    else:
        form = StudentForm()
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Add Student'})


@login_required
@user_passes_test(is_admin)
def student_edit(request, pk):
    """Edit an existing student profile."""
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully.')
            return redirect('student_list')
    else:
        form = StudentForm(instance=student)
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Edit Student'})


@login_required
def student_dashboard_data(request):
    """Render student's personal attendance and fee summary."""
    if request.user.role != 'student':
        return redirect('dashboard')

    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('dashboard')

    payments = FeePayment.objects.filter(student=student).select_related('fee_structure')
    total_paid = sum(p.amount_paid for p in payments if p.status == 'paid')

    total_days = Attendance.objects.filter(student=student).count()
    present_days = Attendance.objects.filter(student=student, status='P').count()
    attendance_percent = (present_days / total_days * 100) if total_days else 0

    return render(request, 'students/my_dashboard.html', {
        'student': student,
        'payments': payments,
        'total_paid': total_paid,
        'total_days': total_days,
        'present_days': present_days,
        'attendance_percent': attendance_percent,
    })


@login_required
@user_passes_test(is_admin)
def student_bulk_import(request):
    """Bulk import students from an uploaded Excel (.xlsx) workbook."""
    if request.method == 'POST' and request.FILES.get('file'):
        file = request.FILES['file']
        try:
            wb = openpyxl.load_workbook(file)
            sheet = wb.active
        except Exception as exc:
            messages.error(request, f'Invalid Excel file: {exc}')
            return redirect('student_bulk_import')

        created = 0
        errors = []

        for idx, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
            try:
                if not row or not row[0]:
                    continue

                padded = list(row) + [None] * max(0, 11 - len(row))
                username = str(padded[0]).strip()
                first_name = str(padded[1] or '').strip()
                last_name = str(padded[2] or '').strip()
                email = str(padded[3] or '').strip()
                phone = str(padded[4] or '').strip()
                admission_no = str(padded[5] or '').strip()
                roll_no = str(padded[6] or '0').strip()
                class_name = str(padded[7] or '').strip()
                section_name = str(padded[8] or '').strip()
                dob = _parse_excel_date(padded[9], date(2010, 1, 1))
                gender = str(padded[10] or 'male').strip().lower()

                user, user_created = User.objects.get_or_create(
                    username=username,
                    defaults={
                        'first_name': first_name,
                        'last_name': last_name,
                        'email': email,
                        'phone': phone,
                        'role': 'student',
                        'password': make_password('student123'),
                    },
                )

                if user_created:
                    cls = Class.objects.filter(name__iexact=class_name).first() if class_name else None
                    sec = None
                    if cls and section_name:
                        sec = Section.objects.filter(
                            name__iexact=section_name, class_name=cls
                        ).first()

                    Student.objects.create(
                        user=user,
                        admission_number=admission_no or f"ADM{user.id:04d}",
                        roll_number=roll_no,
                        current_class=cls,
                        section=sec,
                        date_of_birth=dob,
                        gender=gender if gender in ('male', 'female', 'other') else 'male',
                    )
                    created += 1

            except Exception as exc:
                errors.append(f"Row {idx}: {exc}")

        messages.success(request, f'{created} students imported.')
        for err in errors[:10]:
            messages.error(request, err)
        return redirect('student_bulk_import')

    return render(request, 'students/bulk_import.html')
