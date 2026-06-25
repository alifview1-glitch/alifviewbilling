import decimal  # ✅ যোগ করতে হবে
from rest_framework import viewsets, status, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.views import APIView
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Sum, Count
from .models import Zone, Package, CustomerProfile, BillingLedger
from .serializers import ZoneSerializer, PackageSerializer, CustomerProfileSerializer, BillingLedgerSerializer

class ZoneViewSet(viewsets.ModelViewSet):
    queryset = Zone.objects.all()
    serializer_class = ZoneSerializer

class PackageViewSet(viewsets.ModelViewSet):
    queryset = Package.objects.all()
    serializer_class = PackageSerializer

class CustomerProfileViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    queryset = CustomerProfile.objects.all()
    serializer_class = CustomerProfileSerializer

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

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        data = request.data
        
        user = User.objects.create_user(
            username=data.get('username'),
            password=data.get('password'),
            first_name=data.get('first_name', ''),
            last_name=data.get('last_name', ''),
            email=data.get('email', '')
        )
        
        last_profile = CustomerProfile.objects.last()
        next_id = (last_profile.id + 1) if last_profile else 1
        generated_id = f"AV-2026-{next_id:03d}"
        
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

class BillingLedgerViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    queryset = BillingLedger.objects.all().order_by('-posted_date')  # ✅ order_index -> order_by
    serializer_class = BillingLedgerSerializer

    @action(detail=False, methods=['post'])
    @transaction.atomic
    def collect_payment(self, request):
        customer_id = request.data.get('customer_id')
        amount = request.data.get('amount')
        payment_method = request.data.get('payment_method')
        ref_no = request.data.get('reference_no')
        desc = request.data.get('description', '')

        try:
            customer = CustomerProfile.objects.get(id=customer_id)
            
            ledger = BillingLedger.objects.create(
                customer=customer,
                transaction_type=payment_method,
                amount=amount,
                reference_no=ref_no,
                description=desc
            )
            
            customer.current_balance += decimal.Decimal(amount)  # ✅ decimal ইম্পোর্ট করা
            customer.save()
            
            return Response({
                'status': 'Payment Collected Successfully', 
                'current_balance': str(customer.current_balance)
            }, status=status.HTTP_200_OK)
        except CustomerProfile.DoesNotExist:
            return Response({'error': 'Customer Not Found'}, status=status.HTTP_404_NOT_FOUND)

class DashboardStatsView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        total_customers = CustomerProfile.objects.count()
        active_customers = CustomerProfile.objects.filter(is_active=True).count()
        inactive_customers = total_customers - active_customers
        
        total_collection = BillingLedger.objects.filter(
            transaction_type__in=['CASH', 'BKASH', 'NAGAD', 'WALLET']
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        
        total_due = CustomerProfile.objects.filter(
            current_balance__lt=0
        ).aggregate(Sum('current_balance'))['current_balance__sum'] or 0
        
        return Response({
            'total_customers': total_customers,
            'active_customers': active_customers,
            'inactive_customers': inactive_customers,
            'total_collection': total_collection,
            'total_due': abs(total_due),
            'open_tickets': 0,
        })