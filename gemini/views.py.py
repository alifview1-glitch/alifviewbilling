from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.contrib.auth.models import User
from django.db import transaction
from .models import Zone, Package, CustomerProfile, BillingLedger
from .serializers import ZoneSerializer, PackageSerializer, CustomerProfileSerializer, BillingLedgerSerializer

# ১. জোন এপিআই
class ZoneViewSet(viewsets.ModelViewSet):
    queryset = Zone.objects.all()
    serializer_class = ZoneSerializer

# ২. প্যাকেজ এপিআই
class PackageViewSet(viewsets.ModelViewSet):
    queryset = Package.objects.all()
    serializer_class = PackageSerializer

# ৩. কাস্টমার ম্যানেজমেন্ট এপিআই (ভিডিওর ফর্ম ও ফিল্টারিং লজিক)
class CustomerProfileViewSet(viewsets.ModelViewSet):
    queryset = CustomerProfile.objects.all()
    serializer_class = CustomerProfileSerializer

    # কাস্টমার লিস্ট ফিল্টার করার সুবিধা (জোন এবং একটিভ স্ট্যাটাস অনুযায়ী)
    def get_queryset(self):
        queryset = CustomerProfile.objects.all()
        zone_id = self.request.query_params.get('zone', None)
        status_param = self.request.query_params.get('status', None)
        
        if zone_id:
            queryset = queryset.filter(zone_id=zone_id)
        if status_param:
            is_active = status_param.lower() == 'active'
            queryset = queryset.filter(is_active=is_active)
        return queryset

    # নতুন কাস্টমার তৈরি করার কাস্টম মেথড (User এবং Profile একসাথে তৈরি হবে)
    @transaction.atomic
    def create(self, request, *args, **kwargs):
        data = request.data
        
        # প্রথমে জ্যাঙ্গোর ডিফল্ট ইউজার তৈরি
        user = User.objects.create_user(
            username=data.get('username'),
            password=data.get('password'),
            first_name=data.get('first_name', ''),
            last_name=data.get('last_name', ''),
            email=data.get('email', '')
        )
        
        # কাস্টমার প্রোফাইল ডাটা প্রিপেয়ার
        profile_data = data.copy()
        
        # অটোমেটিক ইউনিক কাস্টমার আইডি জেনারেশন (যেমন: AV-2026-001)
        last_profile = CustomerProfile.objects.last()
        next_id = (last_profile.id + 1) if last_profile else 1
        generated_id = f"AV-2026-{next_id:03d}"
        
        # প্রোফাইল সেভ
        profile = CustomerProfile.objects.create(
            user=user,
            customer_id=generated_id,
            mobile_primary=data.get('mobile_primary'),
            mobile_secondary=data.get('mobile_secondary'),
            nid_number=data.get('nid_number'),
            address=data.get('address'),
            zone_id=data.get('zone'),
            pop_name=data.get('pop_name'),
            olt_name=data.get('olt_name'),
            pon_port=data.get('pon_port'),
            splitter_id=data.get('splitter_id'),
            box_number=data.get('box_number'),
            vlan_id=data.get('vlan_id'),
            switch_port=data.get('switch_port'),
            connection_type=data.get('connection_type', 'PPPoE'),
            ip_address=data.get('ip_address'),
            mac_address=data.get('mac_address'),
            package_id=data.get('package'),
            billing_date=data.get('billing_date', 1)
        )
        
        serializer = self.get_serializer(profile)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

# ৪. বিলিং ও পেমেন্ট কালেকশন এপিআই
class BillingLedgerViewSet(viewsets.ModelViewSet):
    queryset = BillingLedger.objects.all().order_index('-posted_date')
    serializer_class = BillingLedgerSerializer

    # কাস্টমারের পেমেন্ট রিসিভ করার কাস্টম এপিআই (বিকাশ/নগদ/ক্যাশ)
    @action(detail=False, methods=['post'])
    @transaction.atomic
    def collect_payment(self, request):
        customer_id = request.data.get('customer_id')
        amount = request.data.get('amount')
        payment_method = request.data.get('payment_method') # CASH, BKASH, NAGAD
        ref_no = request.data.get('reference_no')
        desc = request.data.get('description', '')

        try:
            customer = CustomerProfile.objects.get(id=customer_id)
            
            # লেজারে এন্ট্রি করা
            ledger = BillingLedger.objects.create(
                customer=customer,
                transaction_type=payment_method,
                amount=amount,
                reference_no=ref_no,
                description=desc
            )
            
            # কাস্টমারের কারেন্ট ব্যালেন্স আপডেট করা (পেমেন্ট করলে ব্যালেন্স পজিটিভ হবে)
            customer.current_balance += decimal.Decimal(amount)
            customer.save()
            
            return Response({'status': 'Payment Collected Successfully', 'current_balance': str(customer.current_balance)}, status=status.HTTP_200_OK)
        except CustomerProfile.DoesNotExist:
            return Response({'error': 'Customer Not Found'}, status=status.HTTP_404_NOT_FOUND)