from rest_framework import serializers
from .models import Group, Expense, ExpenseSplit
from django.contrib.auth.models import User


class UserSerializer(serializers.ModelSerializer):
    """User ka basic info"""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class GroupSerializer(serializers.ModelSerializer):
    """Group ka data"""
    members = UserSerializer(many=True, read_only=True)
    member_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )
    
    class Meta:
        model = Group
        fields = ['id', 'name', 'description', 'created_by', 'members', 'member_ids', 'created_at']
        read_only_fields = ['created_by', 'created_at']
    
    def create(self, validated_data):
        member_ids = validated_data.pop('member_ids', [])
        group = Group.objects.create(**validated_data)
        
        if member_ids:
            members = User.objects.filter(id__in=member_ids)
            group.members.set(members)
        
        # Creator ko bhi member banao
        group.members.add(validated_data['created_by'])
        return group


class ExpenseSplitSerializer(serializers.ModelSerializer):
    """Split ka data"""
    user = UserSerializer(read_only=True)
    user_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = ExpenseSplit
        fields = ['id', 'user', 'user_id', 'amount', 'percentage']


class ExpenseSerializer(serializers.ModelSerializer):
    """Expense ka complete data"""
    splits = ExpenseSplitSerializer(many=True, required=False)
    paid_by_name = serializers.CharField(source='paid_by.username', read_only=True)
    
    class Meta:
        model = Expense
        fields = ['id', 'group', 'description', 'amount', 'paid_by', 'paid_by_name', 
                  'split_type', 'date', 'splits', 'created_at']
        read_only_fields = ['created_at']
    
    def create(self, validated_data):
        splits_data = validated_data.pop('splits', [])
        expense = Expense.objects.create(**validated_data)
        
        # Agar splits nahi diye to equal split kar do
        if not splits_data:
            members = expense.group.members.all()
            split_amount = expense.amount / members.count()
            
            for member in members:
                ExpenseSplit.objects.create(
                    expense=expense,
                    user=member,
                    amount=split_amount
                )
        else:
            # Manual splits create karo
            for split_data in splits_data:
                ExpenseSplit.objects.create(
                    expense=expense,
                    user_id=split_data['user_id'],
                    amount=split_data.get('amount', 0),
                    percentage=split_data.get('percentage')
                )
        
        return expense