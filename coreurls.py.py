from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ZoneViewSet, PackageViewSet, CustomerProfileViewSet, 
    BillingLedgerViewSet, DashboardStatsView
)

router = DefaultRouter()
router.register('zones', ZoneViewSet)
router.register('packages', PackageViewSet)
router.register('customers', CustomerProfileViewSet)
router.register('ledger', BillingLedgerViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('dashboard/stats/', DashboardStatsView.as_view(), name='dashboard-stats'),
]