import librouteros
from celery import shared_task
from .models import CustomerProfile

@shared_task
def sync_mikrotik_status():
    # মাইক্রোটিক রাউটারে রিয়েল কানেকশন চেক ও অটো-ডিসকানেক্ট লজিক
    customers = CustomerProfile.objects.filter(is_active=False)
    for c in customers:
        # এখানে রাউটারে API কমান্ড যাবে
        print(f"Disconnecting {c.user.username} from Mikrotik")