from django.db import models
from django.contrib.auth.models import User

class Group(models.Model):
    """Group jisme log expenses share karte hain"""
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_groups')
    members = models.ManyToManyField(User, related_name='expense_groups')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name


class Expense(models.Model):
    """Individual expense entry"""
    SPLIT_CHOICES = [
        ('EQUAL', 'Equal Split'),
        ('EXACT', 'Exact Amount'),
        ('PERCENTAGE', 'Percentage'),
    ]
    
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='expenses')
    description = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='paid_expenses')
    split_type = models.CharField(max_length=20, choices=SPLIT_CHOICES, default='EQUAL')
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.description} - ₹{self.amount}"


class ExpenseSplit(models.Model):
    """Har member ka share"""
    expense = models.ForeignKey(Expense, on_delete=models.CASCADE, related_name='splits')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.username} owes ₹{self.amount}"