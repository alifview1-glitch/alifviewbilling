from django.contrib import admin
from .models import Zone, Package, CustomerProfile, BillingLedger

@admin.register(Zone)
class ZoneAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'created_at']
    search_fields = ['name']

@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'package_type', 'speed_mbps', 'monthly_price', 'is_active']
    list_filter = ['package_type', 'is_active']
    search_fields = ['name']

@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ['customer_id', 'user', 'mobile_primary', 'zone', 'package', 'is_active', 'current_balance', 'onu_signal_dbm']
    list_filter = ['is_active', 'zone', 'package']
    search_fields = ['customer_id', 'user__username', 'mobile_primary', 'nid_number']
    readonly_fields = ['current_balance', 'onu_signal_dbm']

@admin.register(BillingLedger)
class BillingLedgerAdmin(admin.ModelAdmin):
    list_display = ['customer', 'transaction_type', 'amount', 'posted_date', 'reference_no']
    list_filter = ['transaction_type', 'posted_date']
    search_fields = ['customer__customer_id', 'reference_no']
    readonly_fields = ['posted_date']