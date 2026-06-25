from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Zone, Package, CustomerProfile, BillingLedger

# জোন সিরিয়ালাইজার
class ZoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = Zone
        fields = '__all__'

# প্যাকেজ সিরিয়ালাইজার
class PackageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Package
        fields = '__all__'

# কাস্টমার প্রোফাইল সিরিয়ালাইজার (ভিডিওর এ-টু-জেড ডাটা ফিল্ড ফ্রন্টএন্ডে পাঠানোর জন্য)
class CustomerProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    first_name = serializers.CharField(source='user.first_name')
    last_name = serializers.CharField(source='user.last_name')
    email = serializers.CharField(source='user.email')
    zone_name = serializers.CharField(source='zone.name', read_only=True)
    package_name = serializers.CharField(source='package.name', read_only=True)
    package_speed = serializers.IntegerField(source='package.speed_mbps', read_only=True)

    class Meta:
        model = CustomerProfile
        fields = [
            'id', 'username', 'first_name', 'last_name', 'email', 'customer_id',
            'mobile_primary', 'mobile_secondary', 'nid_number', 'address',
            'zone', 'zone_name', 'pop_name', 'olt_name', 'pon_port', 
            'splitter_id', 'box_number', 'vlan_id', 'switch_port',
            'connection_type', 'ip_address', 'mac_address', 
            'package', 'package_name', 'package_speed', 'billing_date', 
            'is_active', 'current_balance', 'onu_signal_dbm', 'distance_from_olt_meters'
        ]

# বিলিং ও পেমেন্ট লেজার সিরিয়ালাইজার
class BillingLedgerSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.user.get_full_name', read_only=True)
    customer_uid = serializers.CharField(source='customer.customer_id', read_only=True)

    class Meta:
        model = BillingLedger
        fields = '__all__'