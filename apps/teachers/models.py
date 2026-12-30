from django.db import models
from django.conf import settings
from apps.academics.models import Class, Subject

class Teacher(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='teacher_profile'
    )
    employee_id = models.CharField(max_length=20, unique=True)
    subjects = models.ManyToManyField(Subject, blank=True, related_name='teachers')
    classes = models.ManyToManyField(Class, blank=True, related_name='teachers')
    qualification = models.CharField(max_length=100, blank=True)
    joining_date = models.DateField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.employee_id})"
