from datetime import date, datetime

import openpyxl
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.hashers import make_password
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.models import User
from apps.accounts.permissions import is_admin
from .forms import TeacherForm
from .models import Teacher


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
def teacher_list(request):
    """List all teachers for admins."""
    teachers = Teacher.objects.select_related('user').all()
    return render(request, 'teachers/teacher_list.html', {'teachers': teachers})


@login_required
@user_passes_test(is_admin)
def teacher_add(request):
    """Create a teacher profile."""
    if request.method == 'POST':
        form = TeacherForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Teacher added successfully.')
            return redirect('teacher_list')
    else:
        form = TeacherForm()
    return render(request, 'teachers/teacher_form.html', {'form': form, 'title': 'Add Teacher'})


@login_required
@user_passes_test(is_admin)
def teacher_edit(request, pk):
    """Edit an existing teacher profile."""
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        form = TeacherForm(request.POST, instance=teacher)
        if form.is_valid():
            form.save()
            messages.success(request, 'Teacher updated successfully.')
            return redirect('teacher_list')
    else:
        form = TeacherForm(instance=teacher)
    return render(request, 'teachers/teacher_form.html', {'form': form, 'title': 'Edit Teacher'})


@login_required
@user_passes_test(is_admin)
def teacher_bulk_import(request):
    """Bulk import teachers from an uploaded Excel (.xlsx) workbook."""
    if request.method == 'POST' and request.FILES.get('file'):
        file = request.FILES['file']
        try:
            wb = openpyxl.load_workbook(file)
            sheet = wb.active
        except Exception as exc:
            messages.error(request, f'Invalid Excel file: {exc}')
            return redirect('teacher_bulk_import')

        created = 0
        errors = []

        for idx, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
            try:
                if not row or not row[0]:
                    continue

                padded = list(row) + [None] * max(0, 8 - len(row))
                username = str(padded[0]).strip()
                first_name = str(padded[1] or '').strip()
                last_name = str(padded[2] or '').strip()
                email = str(padded[3] or '').strip()
                phone = str(padded[4] or '').strip()
                emp_id = str(padded[5] or '').strip()
                qualification = str(padded[6] or '').strip()
                joining_date = _parse_excel_date(padded[7], date(2020, 1, 1))

                user, user_created = User.objects.get_or_create(
                    username=username,
                    defaults={
                        'first_name': first_name,
                        'last_name': last_name,
                        'email': email,
                        'phone': phone,
                        'role': 'teacher',
                        'password': make_password('teacher123'),
                    },
                )

                if user_created:
                    Teacher.objects.create(
                        user=user,
                        employee_id=emp_id or f"EMP{user.id:04d}",
                        qualification=qualification,
                        joining_date=joining_date,
                    )
                    created += 1

            except Exception as exc:
                errors.append(f"Row {idx}: {exc}")

        messages.success(request, f'{created} teachers imported.')
        for err in errors[:5]:
            messages.error(request, err)
        return redirect('teacher_bulk_import')

    return render(request, 'teachers/bulk_import.html')
