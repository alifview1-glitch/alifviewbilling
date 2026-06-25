from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

# ১. জোন বা এরিয়া ম্যানেজমেন্ট (যেমন: Mirpur 12, Eastern Housing)
class Zone(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def __str__(self):
        return self.name

# ২. ইন্টারনেট প্যাকেজ ও স্পিড ম্যানেজমেন্ট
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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.speed_mbps} Mbps ({self.monthly_price} BDT)"

# ৩. কাস্টমার প্রোফাইল (ভিডিওর হুবহু এ-টু-জেড ফিল্ডস)
class CustomerProfile(models.Model):
    CONNECTION_TYPES = [
        ('PPPoE', 'PPPoE'),
        ('STATIC', 'Static IP'),
        ('DHCP', 'DHCP'),
    ]
    
    # Personal Info
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='isp_profile')
    customer_id = models.CharField(max_length=50, unique=True) # Auto-generated ID
    mobile_primary = models.CharField(max_length=15)
    mobile_secondary = models.CharField(max_length=15, blank=True, null=True)
    nid_number = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField()
    
    # Location & POP Mapping
    zone = models.ForeignKey(Zone, on_delete=models.SET_NULL, null=True)
    pop_name = models.CharField(max_length=100, blank=True, null=True)
    
    # Hardware & Optical Network Architecture (For Topology Map)
    olt_name = models.CharField(max_length=100, blank=True, null=True)
    pon_port = models.IntegerField(blank=True, null=True)
    splitter_id = models.CharField(max_length=50, blank=True, null=True)
    box_number = models.CharField(max_length=50, blank=True, null=True)
    vlan_id = models.IntegerField(blank=True, null=True)
    switch_port = models.CharField(max_length=50, blank=True, null=True)
    
    # Network Configuration
    connection_type = models.CharField(max_length=10, choices=CONNECTION_TYPES, default='PPPoE')
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    mac_address = models.CharField(max_length=17, blank=True, null=True)
    
    # Package & Status
    package = models.ForeignKey(Package, on_delete=models.PROTECT)
    billing_date = models.IntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(31)])
    is_active = models.BooleanField(default=True)
    current_balance = models.DecimalField(max_digits=10, decimal_digits=2, default=0.00)
    
    # Live Optical Telemetry (For Fiber Cut Tracking)
    onu_signal_dbm = models.FloatField(default=-22.0) # লাইভ পাওয়ার সিগন্যাল
    distance_from_olt_meters = models.FloatField(default=0.0) # ওএলটি থেকে দূরত্ব

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def __str__(self):
        return f"[{self.customer_id}] {self.user.get_full_name() or self.user.username}"

# ৪. বিলিং লেজার ও পেমেন্ট হিস্ট্রি (Accounts Module)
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
    reference_no = models.CharField(max_length=100, blank=True, null=True) # ট্রানজেকশন আইডি বা ভাউচার নং
    description = models.TextField(blank=True, null=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def __str__(self):
        return f"{self.customer.customer_id} - {self.transaction_type} - {self.amount} BDT"