from rest_framework import serializers
from .models import Payment, Settlement, SettlementTransaction
from django.contrib.auth.models import User


class PaymentSerializer(serializers.ModelSerializer):
    """Payment data"""
    payer_name = serializers.CharField(source='payer.username', read_only=True)
    receiver_name = serializers.CharField(source='receiver.username', read_only=True)
    group_name = serializers.CharField(source='group.name', read_only=True)
    
    class Meta:
        model = Payment
        fields = [
            'id', 'group', 'group_name', 'payer', 'payer_name', 
            'receiver', 'receiver_name', 'amount', 'payment_method', 
            'status', 'transaction_id', 'notes', 'payment_date', 'completed_at'
        ]
        read_only_fields = ['payment_date', 'completed_at']
    
    def create(self, validated_data):
        # Default status pending rakho
        validated_data['status'] = 'PENDING'
        return super().create(validated_data)


class SettlementTransactionSerializer(serializers.ModelSerializer):
    """Settlement transaction data"""
    payer_name = serializers.CharField(source='payer.username', read_only=True)
    receiver_name = serializers.CharField(source='receiver.username', read_only=True)
    
    class Meta:
        model = SettlementTransaction
        fields = ['id', 'payer', 'payer_name', 'receiver', 'receiver_name', 'amount', 'is_completed']


class SettlementSerializer(serializers.ModelSerializer):
    """Settlement with transactions"""
    transactions = SettlementTransactionSerializer(many=True, read_only=True)
    group_name = serializers.CharField(source='group.name', read_only=True)
    
    class Meta:
        model = Settlement
        fields = ['id', 'group', 'group_name', 'transactions', 'created_at', 'is_settled', 'settled_at']
        read_only_fields = ['created_at', 'settled_at']