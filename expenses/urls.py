from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import GroupViewSet, ExpenseViewSet

router = DefaultRouter()
router.register(r'groups', GroupViewSet, basename='group')
router.register(r'items', ExpenseViewSet, basename='expense')

urlpatterns = [
    path('', include(router.urls)),
]