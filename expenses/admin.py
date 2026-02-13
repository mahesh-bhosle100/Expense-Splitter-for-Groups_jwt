from django.contrib import admin
from .models import Group, Expense, ExpenseSplit


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_by', 'created_at']
    search_fields = ['name']
    filter_horizontal = ['members']


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ['description', 'amount', 'paid_by', 'group', 'date']
    list_filter = ['split_type', 'date']
    search_fields = ['description']


@admin.register(ExpenseSplit)
class ExpenseSplitAdmin(admin.ModelAdmin):
    list_display = ['expense', 'user', 'amount', 'percentage']
    list_filter = ['expense__group']