from django.db import models
from apps.academics.models import Class, Section, Subject
from apps.teachers.models import Teacher

class Timetable(models.Model):
    DAY_CHOICES = (
        ('monday', 'Monday'),
        ('tuesday', 'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'),
        ('friday', 'Friday'),
        ('saturday', 'Saturday'),
    )

    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='timetables')
    day = models.CharField(max_length=10, choices=DAY_CHOICES)
    period_number = models.PositiveIntegerField()  # 1, 2, 3...
    start_time = models.TimeField()
    end_time = models.TimeField()
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        unique_together = ('section', 'day', 'period_number')
        ordering = ['day', 'period_number']

    def __str__(self):
        return f"{self.section} - {self.get_day_display()} Period {self.period_number}: {self.subject}"
