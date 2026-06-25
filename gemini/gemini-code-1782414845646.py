from rest_framework import viewsets, permissions
from .models import CustomerProfile
from .serializers import CustomerProfileSerializer

class CustomerProfileViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    queryset = CustomerProfile.objects.all()
    serializer_class = CustomerProfileSerializer
    # এখন শুধু অথেন্টিকেটেড ইউজাররা ডাটা দেখতে পারবে।