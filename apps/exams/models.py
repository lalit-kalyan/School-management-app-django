from django.db import models
from django.conf import settings
from apps.students.models import Student
from apps.academics.models import Class, Subject, AcademicYear

class Exam(models.Model):
    name = models.CharField(max_length=100)  # Mid Term, Final, Unit Test
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    classes = models.ManyToManyField(Class, related_name='exams')
    start_date = models.DateField()
    end_date = models.DateField()
    is_published = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} ({self.academic_year})"

class ExamSchedule(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='schedules')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    class_name = models.ForeignKey(Class, on_delete=models.CASCADE)
    exam_date = models.DateField()
    max_marks = models.PositiveIntegerField(default=100)
    pass_marks = models.PositiveIntegerField(default=33)

    def __str__(self):
        return f"{self.exam} - {self.subject} ({self.class_name})"

class Marks(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='marks')
    exam_schedule = models.ForeignKey(ExamSchedule, on_delete=models.CASCADE)
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2)
    remarks = models.CharField(max_length=100, blank=True)
    entered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )

    class Meta:
        unique_together = ('student', 'exam_schedule')

    def __str__(self):
        return f"{self.student} - {self.exam_schedule.subject}: {self.marks_obtained}"

    @property
    def percentage(self):
        if self.exam_schedule.max_marks:
            return (self.marks_obtained / self.exam_schedule.max_marks) * 100
        return 0
