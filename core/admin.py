from django.contrib import admin
from .models import MasterAppliance, UserAppliance, MonthlyBill

@admin.register(MasterAppliance)
class MasterApplianceAdmin(admin.ModelAdmin):
    list_display = ('category_name', 'min_watts', 'max_watts')

@admin.register(UserAppliance)
class UserApplianceAdmin(admin.ModelAdmin):
    list_display = ('user', 'category', 'custom_name', 'watts', 'usage_frequency')
    list_filter = ('category', 'usage_frequency')

@admin.register(MonthlyBill)
class MonthlyBillAdmin(admin.ModelAdmin):
    list_display = ('user', 'month', 'year', 'total_units', 'calculated_cost')
    list_filter = ('month', 'year')
