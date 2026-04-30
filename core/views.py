import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.template.loader import get_template
from django.db.models import Sum

from xhtml2pdf import pisa

from .models import MasterAppliance, UserAppliance, MonthlyBill
from .forms import RegistrationForm, UserApplianceForm

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'home.html')

def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = RegistrationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def dashboard(request):
    appliances = request.user.appliances.all()
    
    total_daily_kwh = sum(app.daily_kwh for app in appliances)
    total_monthly_kwh = total_daily_kwh * 30
    
    # Simple bill prediction calculation (e.g. 1 kWh = ₹8)
    rate_per_kwh = 8.0
    bill_prediction = total_monthly_kwh * rate_per_kwh
    
    overuse_alert = total_monthly_kwh > 500
    
    context = {
        'appliances': appliances,
        'total_daily_kwh': round(total_daily_kwh, 2),
        'total_monthly_kwh': round(total_monthly_kwh, 2),
        'bill_prediction': round(bill_prediction, 2),
        'overuse_alert': overuse_alert,
    }
    return render(request, 'dashboard.html', context)

@login_required
def add_appliance(request):
    if request.method == 'POST':
        form = UserApplianceForm(request.POST)
        if form.is_valid():
            appliance = form.save(commit=False)
            appliance.user = request.user
            appliance.save()
            return redirect('dashboard')
    else:
        form = UserApplianceForm()
        
    return render(request, 'add_appliance.html', {'form': form})

@login_required
def edit_appliance(request, appliance_id):
    appliance = get_object_or_404(UserAppliance, id=appliance_id, user=request.user)
    if request.method == 'POST':
        form = UserApplianceForm(request.POST, instance=appliance)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = UserApplianceForm(instance=appliance)
        
    return render(request, 'edit_appliance.html', {'form': form, 'appliance': appliance})

@login_required
def delete_appliance(request, appliance_id):
    appliance = get_object_or_404(UserAppliance, id=appliance_id, user=request.user)
    if request.method == 'POST':
        appliance.delete()
    return redirect('dashboard')

@login_required
def suggest_watts(request):
    category = request.GET.get('category')
    master_app = MasterAppliance.objects.filter(category_name=category).first()
    if master_app:
        # Provide the average of min and max as suggestion
        suggestion = (master_app.min_watts + master_app.max_watts) // 2
        return JsonResponse({'success': True, 'suggested_watts': suggestion, 'range': f"{master_app.min_watts}W - {master_app.max_watts}W"})
    return JsonResponse({'success': False})

@login_required
def analysis(request):
    appliances = request.user.appliances.all()
    
    # Prepare data for Chart.js
    pie_labels = [app.category if app.category != 'Other' else app.custom_name for app in appliances]
    pie_data = [app.daily_kwh for app in appliances]
    
    context = {
        'pie_labels': pie_labels,
        'pie_data': pie_data,
    }
    return render(request, 'analysis.html', context)

@login_required
def tips(request):
    appliances = request.user.appliances.all()
    dynamic_tips = []
    
    for app in appliances:
        if app.category == 'AC' and app.usage_frequency == 'Frequently':
            dynamic_tips.append("Try setting your AC to 24°C to save up to 6% per degree.")
        if app.category == 'Fridge':
            dynamic_tips.append("Ensure your fridge is well-sealed and not over-packed to reduce energy use.")
        if app.category == 'Fan' and app.usage_frequency == 'Frequently':
            dynamic_tips.append("Turn off fans when you leave the room. Fans cool people, not rooms.")
        if app.category == 'TV' and app.usage_frequency != 'Rarely':
            dynamic_tips.append("Reduce the brightness of your TV to save power and reduce eye strain.")
        if app.category == 'Water Motor':
            dynamic_tips.append("Ensure your water motor is serviced regularly to avoid drawing excess power.")
            
    context = {
        'dynamic_tips': set(dynamic_tips), # Use set to avoid duplicates
    }
    return render(request, 'tips.html', context)

@login_required
def report(request):
    appliances = request.user.appliances.all()
    total_monthly_kwh = sum(app.monthly_kwh for app in appliances)
    
    context = {
        'appliances': appliances,
        'total_monthly_kwh': round(total_monthly_kwh, 2),
        'date': datetime.date.today(),
        'user': request.user,
    }
    return render(request, 'report.html', context)

@login_required
def download_report(request):
    appliances = request.user.appliances.all()
    total_monthly_kwh = sum(app.monthly_kwh for app in appliances)
    rate_per_kwh = 8.0
    cost = total_monthly_kwh * rate_per_kwh
    
    # Save monthly bill snapshot
    now = datetime.datetime.now()
    MonthlyBill.objects.update_or_create(
        user=request.user,
        month=now.month,
        year=now.year,
        defaults={'total_units': total_monthly_kwh, 'calculated_cost': cost}
    )
    
    context = {
        'appliances': appliances,
        'total_monthly_kwh': round(total_monthly_kwh, 2),
        'cost': round(cost, 2),
        'date': datetime.date.today(),
        'user': request.user,
    }
    
    template_path = 'report_pdf.html'
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="VoltTrack_Report_{now.strftime("%Y_%m")}.pdf"'
    
    template = get_template(template_path)
    html = template.render(context)
    
    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
       return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response
