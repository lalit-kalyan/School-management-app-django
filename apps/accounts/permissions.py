from django.db.models import Q


def is_admin(user):
    """Return True for authenticated admin users and Django superusers."""
    return user.is_authenticated and (user.role == 'admin' or user.is_superuser)


def is_fee_manager(user):
    """Return True for admins, superusers, and accountants."""
    return user.is_authenticated and (
        user.role in ('admin', 'accountant') or user.is_superuser
    )


def is_teacher_or_admin(user):
    """Return True for teachers, admins, and superusers."""
    return user.is_authenticated and (
        user.role in ('admin', 'teacher') or user.is_superuser
    )


def notices_for_user(queryset, user):
    """Filter notices by active status and the user's role audience."""
    if is_admin(user):
        return queryset
    role_target_map = {
        'student': 'students',
        'teacher': 'teachers',
        'parent': 'parents',
    }
    target = role_target_map.get(getattr(user, 'role', None))
    active = queryset.filter(is_active=True)
    if target:
        return active.filter(Q(target='all') | Q(target=target))
    return active.filter(target='all')
