from django.db import models
from django.contrib.auth.models import User
from expenses.models import Group


class Payment(models.Model):
    """Settlement payment between users"""
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('CASH', 'Cash'),
        ('UPI', 'UPI'),
        ('BANK_TRANSFER', 'Bank Transfer'),
        ('PAYTM', 'Paytm'),
        ('GPAY', 'Google Pay'),
        ('PHONEPE', 'PhonePe'),
        ('OTHER', 'Other'),
    ]
    
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='payments')
    payer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payments_made')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payments_received')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='CASH')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    notes = models.TextField(blank=True)
    payment_date = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.payer.username} → {self.receiver.username}: ₹{self.amount}"
    
    class Meta:
        ordering = ['-payment_date']


class Settlement(models.Model):
    """Group settlement suggestion"""
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='settlements')
    created_at = models.DateTimeField(auto_now_add=True)
    is_settled = models.BooleanField(default=False)
    settled_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"Settlement for {self.group.name} on {self.created_at.date()}"
    
    class Meta:
        ordering = ['-created_at']


class SettlementTransaction(models.Model):
    """Individual transaction in a settlement"""
    settlement = models.ForeignKey(Settlement, on_delete=models.CASCADE, related_name='transactions')
    payer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='settlement_payments')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='settlement_receipts')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    is_completed = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.payer.username} pays {self.receiver.username}: ₹{self.amount}"