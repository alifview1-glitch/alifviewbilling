import decimal
from datetime import datetime
from celery import shared_task
from django.db import transaction
from .models import CustomerProfile, BillingLedger

@shared_task
def run_automated_daily_billing_cycle():
    today_day = datetime.now().day
    current_time = datetime.now()
    
    active_customers_due_today = CustomerProfile.objects.filter(
        billing_date=today_day,
        is_active=True
    )
    
    for customer in active_customers_due_today:
        with transaction.atomic():
            package_price = customer.package.monthly_price
            
            BillingLedger.objects.create(
                customer=customer,
                transaction_type='BILL',
                amount=package_price,
                reference_no=f"BILL-{current_time.strftime('%Y%m')}-{customer.id}",
                description=f"Automated Monthly Bill for {customer.package.name}"
            )
            
            customer.current_balance -= package_price
            customer.save()
    
    customers_to_suspend = CustomerProfile.objects.filter(
        current_balance__lt=0,
        is_active=True
    )
    
    for customer in customers_to_suspend:
        with transaction.atomic():
            customer.is_active = False
            customer.save()
            print(f"[ALERT] User {customer.customer_id} suspended. Balance: {customer.current_balance} BDT")
    
    return f"Billing cycle completed for {current_time.strftime('%Y-%m-%d')}"

@shared_task
def sync_mikrotik_status():
    try:
        from librouteros import connect
        api = connect(
            username='admin',
            password='your_password',
            host='192.168.88.1'
        )
        
        suspended_users = CustomerProfile.objects.filter(is_active=False)
        for customer in suspended_users:
            try:
                api.path('/ppp/active').remove(
                    .find(name=customer.user.username)
                )
                print(f"Disconnected {customer.user.username} from Mikrotik")
            except:
                pass
    except ImportError:
        print("librouteros not installed. Skipping Mikrotik sync.")
    except Exception as e:
        print(f"Mikrotik connection failed: {e}")