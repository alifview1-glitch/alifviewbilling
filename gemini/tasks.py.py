import decimal
from datetime import datetime
from celery import shared_task
from django.db import transaction
from .models import CustomerProfile, BillingLedger

@shared_task
def run_automated_daily_billing_cycle():
    """
    প্রতিদিন রাত ১২:০১ মিনিটে এই টাস্কটি স্বয়ংক্রিয়ভাবে রান হবে।
    ভিডিওর লজিক অনুযায়ী গ্রাহকের বিলিং ডেট ম্যাচ করলে বিল কাটবে এবং ব্যালেন্স না থাকলে লাইন লক করবে।
    """
    today_day = datetime.now().day
    current_time = datetime.now()
    
    # --- ১. বিল জেনারেশন প্রসেস ---
    # আজকে যাদের বিলিং সাইকেলের ডেট, শুধু তাদের প্রোফাইল কুয়েরি করা
    active_customers_due_today = CustomerProfile.objects.filter(
        billing_date=today_day,
        is_active=True
    )
    
    for customer in active_customers_due_today:
        with transaction.atomic():
            package_price = customer.package.monthly_price
            
            # গ্রাহকের লেজারে মান্থলি বিলের ডেবিট এন্ট্রি যোগ করা
            BillingLedger.objects.create(
                customer=customer,
                transaction_type='BILL',
                amount=package_price,
                reference_no=f"BILL-{current_time.strftime('%Y%m')}-{customer.id}",
                description=f"Automated Monthly Bill for {customer.package.name} ({customer.package.speed_mbps} Mbps)"
            )
            
            # কাস্টমারের কারেন্ট ব্যালেন্স থেকে টাকা কেটে নেওয়া (ব্যালেন্স মাইনাস হবে)
            customer.current_balance -= package_price
            customer.save()

    # --- ২. অটোমেটিক লাইন সাসপেনশন বা লকিং প্রসেস ---
    # বিল কাটার পর যাদের ব্যালেন্স ০ বা তার নিচে চলে গেছে, তাদের লাইন ডিসকানেক্ট করা
    all_customers = CustomerProfile.objects.all()
    
    for customer in all_customers:
        # যদি ব্যালেন্স নেগেটিভ হয় এবং লাইন এখনো একটিভ থাকে
        if customer.current_balance < 0.00 and customer.is_active:
            with transaction.atomic():
                customer.is_active = False
                customer.save()
                
                # এখানে Mikrotik API বা API Command পুশ করার কোড বসবে
                # উদাহরণ: api.run(f'/ppp/active/remove [find name="{customer.user.username}"]')
                print(f"[ALERT] User {customer.customer_id} suspended automatically due to negative balance: {customer.current_balance} BDT")
                
        # যদি গ্রাহক পরে বিল পে করে এবং ব্যালেন্স পজিটিভ (>= 0) হয়, তবে লাইন অটো-একটিভ হবে
        elif customer.current_balance >= 0.00 and not customer.is_active:
            # নিশ্চিত করা যে লাইনটি ফাইবার কাটার কারণে ডাউন নয়, শুধু বিলের কারণে ডাউন ছিল
            if customer.onu_signal_dbm > -28.0:
                with transaction.atomic():
                    customer.is_active = True
                    customer.save()
                    print(f"[SUCCESS] User {customer.customer_id} re-activated automatically. Current Balance: {customer.current_balance} BDT")

    return f"Billing cycle completed for Date: {current_time.strftime('%Y-%m-%d')}"