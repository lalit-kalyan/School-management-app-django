from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.permissions import is_admin, notices_for_user
from .forms import NoticeForm
from .models import Notice


@login_required
def notice_list(request):
    """List notices visible to the logged-in user."""
    notices = notices_for_user(Notice.objects.all(), request.user)
    return render(request, 'notices/notice_list.html', {
        'notices': notices,
        'can_manage': is_admin(request.user),
    })


@login_required
@user_passes_test(is_admin)
def notice_add(request):
    """Create a new notice."""
    if request.method == 'POST':
        form = NoticeForm(request.POST)
        if form.is_valid():
            notice = form.save(commit=False)
            notice.created_by = request.user
            notice.save()
            messages.success(request, 'Notice added successfully.')
            return redirect('notice_list')
    else:
        form = NoticeForm()
    return render(request, 'notices/notice_form.html', {'form': form, 'title': 'Add Notice'})


@login_required
@user_passes_test(is_admin)
def notice_edit(request, pk):
    """Update an existing notice."""
    notice = get_object_or_404(Notice, pk=pk)
    if request.method == 'POST':
        form = NoticeForm(request.POST, instance=notice)
        if form.is_valid():
            form.save()
            messages.success(request, 'Notice updated successfully.')
            return redirect('notice_list')
    else:
        form = NoticeForm(instance=notice)
    return render(request, 'notices/notice_form.html', {'form': form, 'title': 'Edit Notice'})


@login_required
@user_passes_test(is_admin)
def notice_delete(request, pk):
    """Delete an existing notice."""
    notice = get_object_or_404(Notice, pk=pk)
    if request.method == 'POST':
        notice.delete()
        messages.success(request, 'Notice deleted.')
        return redirect('notice_list')
    return render(request, 'notices/notice_confirm_delete.html', {'notice': notice})


@login_required
def notice_detail(request, pk):
    """Display notice detail if the user is allowed to view it."""
    allowed_notices = notices_for_user(Notice.objects.all(), request.user)
    notice = get_object_or_404(allowed_notices, pk=pk)
    return render(request, 'notices/notice_detail.html', {'notice': notice})
