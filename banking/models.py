from django.db import models
from django.contrib.auth.models import AbstractUser
import random
import string

class User(AbstractUser):
    username = models.CharField(max_length=150, unique=True, error_messages={'unique': "A user with that username already exists."})
    ROLE_CHOICES = (
        ('Customer', 'Customer'),
        ('Staff', 'Staff'),
        ('Manager', 'Manager'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Customer')
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.role})"


class Account(models.Model):
    ACCOUNT_TYPE_CHOICES = (
        ('Savings', 'Savings'),
        ('Checking', 'Checking'),
    )
    STATUS_CHOICES = (
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='account')
    account_number = models.CharField(max_length=20, unique=True, blank=True)
    ifsc_code = models.CharField(max_length=15, default='TECH0001')
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPE_CHOICES, default='Savings')
    balance = models.DecimalField(max_digits=15, decimal_places=2, default=0.00) # Increased max_digits for billion dollars
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        if is_new and not self.account_number:
            super().save(*args, **kwargs) # Save to get ID
            self.account_number = f"TA{self.pk:010d}"
            self.save(update_fields=['account_number'])
            return
        elif not self.account_number:
            # Fallback
            self.account_number = f"TA{self.pk:010d}" if self.pk else ''.join(random.choices(string.digits, k=12))

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} - {self.account_number}"


class Transaction(models.Model):
    STATUS_CHOICES = (
        ('Completed', 'Completed'),
        ('Failed', 'Failed'),
    )

    sender = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='sent_transactions')
    receiver = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='received_transactions')
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Completed')

    def __str__(self):
        return f"{self.sender.account_number} -> {self.receiver.account_number} : ${self.amount}"


class Staff(models.Model):
    staff_id = models.AutoField(primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='staff_profile')
    role = models.CharField(max_length=50, default='Staff')

    class Meta:
        db_table = 'staff'

    def __str__(self):
        return f"{self.user.username} - {self.role}"


class Request(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    )
    
    TYPE_CHOICES = (
        ('Account Issue', 'Account Issue'),
        ('Card Replacement', 'Card Replacement'),
        ('Transaction Dispute', 'Transaction Dispute'),
        ('Other', 'Other'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='requests')
    request_type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'request'

    def __str__(self):
        return f"{self.user.username} - {self.request_type} - {self.status}"


class BalanceEditLog(models.Model):
    staff = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='balance_edits')
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='balance_logs')
    old_balance = models.DecimalField(max_digits=15, decimal_places=2)
    new_balance = models.DecimalField(max_digits=15, decimal_places=2)
    reason = models.TextField()
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Edited by {self.staff.username if self.staff else 'Unknown'} for {self.account.account_number}"
