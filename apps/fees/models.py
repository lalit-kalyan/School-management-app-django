from django.db import models
from django.conf import settings
from apps.students.models import Student
from apps.academics.models import Class, AcademicYear

class FeeStructure(models.Model):
    class_name = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='fee_structures')
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.CharField(max_length=100, blank=True)  # Tuition, Transport, etc.

    def __str__(self):
        return f"{self.class_name} - {self.academic_year}: {self.amount}"

class FeePayment(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('partial', 'Partial'),
    )

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='fee_payments')
    fee_structure = models.ForeignKey(FeeStructure, on_delete=models.CASCADE)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateField()
    receipt_number = models.CharField(max_length=30, unique=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='received_fees'
    )
    remarks = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.student} - {self.receipt_number} ({self.amount_paid})"
