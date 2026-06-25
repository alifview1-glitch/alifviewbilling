import random
from .models import CustomerProfile

class NetworkDiagnosticEngine:
    """
    আলিফ ভিউ নেটওয়ার্কের ওএলটি ও অনু মনিটরিং এবং ফাইবার ডাউন ডিটেকশন ইঞ্জিন
    """
    
    @staticmethod
    def check_onu_status(profile_id):
        try:
            customer = CustomerProfile.objects.get(id=profile_id)
            
            # রিয়েল ওএলটি এপিআই না থাকা পর্যন্ত আমরা একটি সিমুলেশন লজিক ব্যবহার করছি
            # বাস্তব ক্ষেত্রে এখানে SNMP বা Telnet দিয়ে OLT থেকে সরাসরি dBm কুয়েরি হবে
            current_signal = customer.onu_signal_dbm
            
            # যদি সিগন্যাল -২৭ dBm এর চেয়ে খারাপ হয়, তবে অনু ডাউন বা ফাইবার লস ধরবে
            if current_signal <= -28.0:
                customer.is_active = False
                # ওএলটি থেকে কত দূরে কাটা পড়েছে তার একটা এস্টিমেটেড হিসাব (OTDR Simulation)
                customer.distance_from_olt_meters = round(random.uniform(500.0, 3000.0), 2)
                customer.save()
                return {
                    "status": "DOWN",
                    "alert": "Critical Optical Loss Detected!",
                    "fiber_cut_distance_meters": customer.distance_from_olt_meters,
                    "onu_signal": f"{current_signal} dBm"
                }
            
            return {
                "status": "ONLINE",
                "onu_signal": f"{current_signal} dBm",
                "distance_meters": customer.distance_from_olt_meters
            }
            
        except CustomerProfile.DoesNotExist:
            return {"error": "Customer profile not found"}