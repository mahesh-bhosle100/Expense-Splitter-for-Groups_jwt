from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PaymentViewSet, SettlementViewSet

router = DefaultRouter()
router.register(r'transactions', PaymentViewSet, basename='payment')
router.register(r'settlements', SettlementViewSet, basename='settlement')

urlpatterns = [
    path('', include(router.urls)),
]