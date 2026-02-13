from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Sum, Q
from django.utils import timezone
from collections import defaultdict
from .models import Payment, Settlement, SettlementTransaction
from .serializers import PaymentSerializer, SettlementSerializer
from expenses.models import Group, ExpenseSplit


class PaymentViewSet(viewsets.ModelViewSet):
    """Payment CRUD operations"""
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    
    def get_queryset(self):
        queryset = Payment.objects.all()
        group_id = self.request.query_params.get('group')
        user_id = self.request.query_params.get('user')
        payment_status = self.request.query_params.get('status')
        
        if group_id:
            queryset = queryset.filter(group_id=group_id)
        
        if user_id:
            queryset = queryset.filter(
                Q(payer_id=user_id) | Q(receiver_id=user_id)
            )
        
        if payment_status:
            queryset = queryset.filter(status=payment_status)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Mark payment as completed"""
        payment = self.get_object()
        payment.status = 'COMPLETED'
        payment.completed_at = timezone.now()
        payment.save()
        
        serializer = self.get_serializer(payment)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel payment"""
        payment = self.get_object()
        payment.status = 'CANCELLED'
        payment.save()
        
        serializer = self.get_serializer(payment)
        return Response(serializer.data)


class SettlementViewSet(viewsets.ModelViewSet):
    """Settlement operations"""
    queryset = Settlement.objects.all()
    serializer_class = SettlementSerializer
    
    def get_queryset(self):
        queryset = Settlement.objects.all()
        group_id = self.request.query_params.get('group')
        
        if group_id:
            queryset = queryset.filter(group_id=group_id)
        
        return queryset
    
    @action(detail=False, methods=['post'])
    def calculate(self, request):
        """Calculate optimal settlement for a group"""
        group_id = request.data.get('group_id')
        
        if not group_id:
            return Response(
                {'error': 'group_id is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            group = Group.objects.get(id=group_id)
        except Group.DoesNotExist:
            return Response(
                {'error': 'Group not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Calculate balances
        balances = {}
        
        for member in group.members.all():
            # Kitna paid kiya
            paid = group.expenses.filter(paid_by=member).aggregate(
                total=Sum('amount')
            )['total'] or 0
            
            # Kitna owe karta hai
            owed = ExpenseSplit.objects.filter(
                expense__group=group,
                user=member
            ).aggregate(total=Sum('amount'))['total'] or 0
            
            balances[member.id] = {
                'user': member,
                'balance': float(paid - owed)
            }
        
        # Separate debtors and creditors
        debtors = []  # Jo dene wale hain
        creditors = []  # Jo lene wale hain
        
        for user_id, data in balances.items():
            if data['balance'] < -0.01:  # Owes money
                debtors.append({'user_id': user_id, 'amount': abs(data['balance'])})
            elif data['balance'] > 0.01:  # Owed money
                creditors.append({'user_id': user_id, 'amount': data['balance']})
        
        # Create settlement
        settlement = Settlement.objects.create(group=group)
        
        # Greedy algorithm for minimal transactions
        transactions = []
        
        i, j = 0, 0
        while i < len(debtors) and j < len(creditors):
            debtor = debtors[i]
            creditor = creditors[j]
            
            # Minimum amount transfer karo
            amount = min(debtor['amount'], creditor['amount'])
            
            # Transaction create karo
            SettlementTransaction.objects.create(
                settlement=settlement,
                payer_id=debtor['user_id'],
                receiver_id=creditor['user_id'],
                amount=amount
            )
            
            transactions.append({
                'payer_id': debtor['user_id'],
                'receiver_id': creditor['user_id'],
                'amount': amount
            })
            
            # Update amounts
            debtor['amount'] -= amount
            creditor['amount'] -= amount
            
            # Move to next if settled
            if debtor['amount'] < 0.01:
                i += 1
            if creditor['amount'] < 0.01:
                j += 1
        
        serializer = self.get_serializer(settlement)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'])
    def mark_settled(self, request, pk=None):
        """Mark settlement as complete"""
        settlement = self.get_object()
        settlement.is_settled = True
        settlement.settled_at = timezone.now()
        settlement.save()
        
        # Mark all transactions as completed
        settlement.transactions.update(is_completed=True)
        
        serializer = self.get_serializer(settlement)
        return Response(serializer.data)