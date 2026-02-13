from django.contrib import admin
from .models import Payment, Settlement, SettlementTransaction


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['payer', 'receiver', 'amount', 'payment_method', 'status', 'payment_date']
    list_filter = ['status', 'payment_method', 'payment_date']
    search_fields = ['payer__username', 'receiver__username', 'transaction_id']
    date_hierarchy = 'payment_date'


@admin.register(Settlement)
class SettlementAdmin(admin.ModelAdmin):
    list_display = ['group', 'created_at', 'is_settled', 'settled_at']
    list_filter = ['is_settled', 'created_at']
    search_fields = ['group__name']


@admin.register(SettlementTransaction)
class SettlementTransactionAdmin(admin.ModelAdmin):
    list_display = ['settlement', 'payer', 'receiver', 'amount', 'is_completed']
    list_filter = ['is_completed']
    search_fields = ['payer__username', 'receiver__username']