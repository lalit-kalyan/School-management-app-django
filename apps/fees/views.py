from io import BytesIO
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import get_template
from xhtml2pdf import pisa

from apps.accounts.permissions import is_fee_manager
from .forms import FeePaymentForm, FeeStructureForm
from .models import FeePayment, FeeStructure

@login_required
@user_passes_test(is_fee_manager)
def fee_structure_list(request):
    structures = FeeStructure.objects.select_related('class_name', 'academic_year').all()
    return render(request, 'fees/structure_list.html', {'structures': structures})

@login_required
@user_passes_test(is_fee_manager)
def fee_structure_add(request):
    if request.method == 'POST':
        form = FeeStructureForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Fee structure added.')
            return redirect('fee_structure_list')
    else:
        form = FeeStructureForm()
    return render(request, 'fees/structure_form.html', {'form': form, 'title': 'Add Fee Structure'})

@login_required
@user_passes_test(is_fee_manager)
def fee_payment_list(request):
    payments = FeePayment.objects.select_related('student__user', 'fee_structure').all()
    return render(request, 'fees/payment_list.html', {'payments': payments})

@login_required
@user_passes_test(is_fee_manager)
def fee_payment_add(request):
    if request.method == 'POST':
        form = FeePaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.received_by = request.user
            payment.save()
            messages.success(request, 'Payment recorded.')
            return redirect('fee_payment_list')
    else:
        form = FeePaymentForm()
    return render(request, 'fees/payment_form.html', {'form': form, 'title': 'Record Payment'})

@login_required
@user_passes_test(is_fee_manager)
def fee_receipt(request, pk):
    payment = get_object_or_404(FeePayment, pk=pk)
    
    template = get_template('fees/receipt_pdf.html')
    html = template.render({'payment': payment})
    
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-8")), result)
    
    if not pdf.err:
        response = HttpResponse(result.getvalue(), content_type='application/pdf')
        student_name = payment.student.user.get_full_name() or payment.student.user.username
        year = payment.fee_structure.academic_year.name
        filename = f"Receipt_{student_name}_{year}.pdf".replace(" ", "_")
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
    
    return HttpResponse("Error generating PDF", status=500)