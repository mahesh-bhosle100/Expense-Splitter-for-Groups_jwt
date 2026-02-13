from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'total_expenses', 'total_paid', 'created_at']
    search_fields = ['user__username', 'user__email', 'phone']
    list_filter = ['created_at']