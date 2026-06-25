from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class Zone(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Package(models.Model):
    PACKAGE_TYPES = [
        ('HOME', 'Home User'),
        ('SOHO', 'SOHO'),
        ('CORP', 'Corporate'),
    ]
    name = models.CharField(max_length=100)
    package_type = models.CharField(max_length=10, choices=PACKAGE_TYPES, default='HOME')
    speed_mbps = models.IntegerField(validators=[MinValueValidator(1)])
    monthly_price = models.DecimalField(max_digits=10, decimal_digits=2)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.speed_mbps} Mbps ({self.monthly_price} BDT)"

class CustomerProfile(models.Model):
    CONNECTION_TYPES = [
        ('PPPoE', 'PPPoE'),
        ('STATIC', 'Static IP'),
        ('DHCP', 'DHCP'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='isp_profile')
    customer_id = models.CharField(max_length=50, unique=True)
    mobile_primary = models.CharField(max_length=15)
    mobile_secondary = models.CharField(max_length=15, blank=True, null=True)
    nid_number = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField()
    
    zone = models.ForeignKey(Zone, on_delete=models.SET_NULL, null=True)
    pop_name = models.CharField(max_length=100, blank=True, null=True)
    
    olt_name = models.CharField(max_length=100, blank=True, null=True)
    pon_port = models.IntegerField(blank=True, null=True)
    splitter_id = models.CharField(max_length=50, blank=True, null=True)
    box_number = models.CharField(max_length=50, blank=True, null=True)
    vlan_id = models.IntegerField(blank=True, null=True)
    switch_port = models.CharField(max_length=50, blank=True, null=True)
    
    connection_type = models.CharField(max_length=10, choices=CONNECTION_TYPES, default='PPPoE')
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    mac_address = models.CharField(max_length=17, blank=True, null=True)
    
    package = models.ForeignKey(Package, on_delete=models.PROTECT)
    billing_date = models.IntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(31)])
    is_active = models.BooleanField(default=True)
    current_balance = models.DecimalField(max_digits=10, decimal_digits=2, default=0.00)
    
    onu_signal_dbm = models.FloatField(default=-22.0)
    distance_from_olt_meters = models.FloatField(default=0.0)

    def __str__(self):
        return f"[{self.customer_id}] {self.user.get_full_name() or self.user.username}"

class BillingLedger(models.Model):
    TRANSACTION_TYPES = [
        ('BILL', 'Monthly Bill Generated'),
        ('CASH', 'Cash Payment'),
        ('BKASH', 'bKash Online Payment'),
        ('NAGAD', 'Nagad Online Payment'),
        ('WALLET', 'Reseller Wallet Transfer'),
        ('DISCOUNT', 'Discount Allowed'),
    ]
    customer = models.ForeignKey(CustomerProfile, on_delete=models.CASCADE, related_name='ledger_entries')
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(max_digits=10, decimal_digits=2)
    posted_date = models.DateTimeField(auto_now_add=True)
    reference_no = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.customer.customer_id} - {self.transaction_type} - {self.amount} BDT"