from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Sum, Q
from .models import Group, Expense, ExpenseSplit
from .serializers import GroupSerializer, ExpenseSerializer
from django.contrib.auth.models import User


class GroupViewSet(viewsets.ModelViewSet):
    """Group CRUD operations"""
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    
    def perform_create(self, serializer):
        # Current user ko created_by set karo
        serializer.save(created_by=self.request.user if self.request.user.is_authenticated else User.objects.first())
    
    @action(detail=True, methods=['get'])
    def balances(self, request, pk=None):
        """Group me har member ka balance nikalo"""
        group = self.get_object()
        balances = {}
        
        for member in group.members.all():
            # Kitna paid kiya
            paid = Expense.objects.filter(
                group=group,
                paid_by=member
            ).aggregate(total=Sum('amount'))['total'] or 0
            
            # Kitna owe karta hai
            owed = ExpenseSplit.objects.filter(
                expense__group=group,
                user=member
            ).aggregate(total=Sum('amount'))['total'] or 0
            
            balances[member.username] = float(paid - owed)
        
        return Response(balances)


class ExpenseViewSet(viewsets.ModelViewSet):
    """Expense CRUD operations"""
    queryset = Expense.objects.all()
    serializer_class = ExpenseSerializer
    
    def get_queryset(self):
        queryset = Expense.objects.all()
        group_id = self.request.query_params.get('group')
        
        if group_id:
            queryset = queryset.filter(group_id=group_id)
        
        return queryset.order_by('-date', '-created_at')
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Total expenses summary"""
        group_id = request.query_params.get('group')
        
        if group_id:
            expenses = Expense.objects.filter(group_id=group_id)
        else:
            expenses = Expense.objects.all()
        
        total = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
        
        return Response({
            'total_expenses': float(total),
            'count': expenses.count()
        })