from django.contrib import admin
from .models import FeeStructure, FeePayment

@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ('class_name', 'academic_year', 'amount', 'description')
    list_filter = ('academic_year', 'class_name')

@admin.register(FeePayment)
class FeePaymentAdmin(admin.ModelAdmin):
    list_display = ('student', 'fee_structure', 'amount_paid', 'payment_date', 'status', 'receipt_number')
    list_filter = ('status', 'payment_date')
    search_fields = ('student__user__username', 'receipt_number')
    raw_id_fields = ('student', 'received_by')
