import os
import django

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'banking_project.settings')
django.setup()

from banking.models import User, Account, Transaction, SupportRequest
from decimal import Decimal

def setup_dummy_data():
    print("Clearing existing data...")
    User.objects.all().delete()

    print("Creating Staff user...")
    staff = User.objects.create_user(username='admin', email='admin@fintech.com', password='password', role='Staff')
    Account.objects.create(user=staff, account_type='Savings', balance=0)

    print("Creating Customers...")
    c1 = User.objects.create_user(username='johndoe', email='john@example.com', password='password', role='Customer')
    a1 = Account.objects.create(user=c1, account_type='Savings', balance=Decimal('5000.00'))

    c2 = User.objects.create_user(username='janedoe', email='jane@example.com', password='password', role='Customer')
    a2 = Account.objects.create(user=c2, account_type='Checking', balance=Decimal('1500.00'))

    c3 = User.objects.create_user(username='robert', email='robert@example.com', password='password', role='Customer')
    a3 = Account.objects.create(user=c3, account_type='Savings', balance=Decimal('250.00'))

    print("Creating Transactions...")
    Transaction.objects.create(sender=a1, receiver=a2, amount=Decimal('500.00'))
    a1.balance -= Decimal('500.00')
    a2.balance += Decimal('500.00')
    a1.save()
    a2.save()

    Transaction.objects.create(sender=a2, receiver=a3, amount=Decimal('200.00'))
    a2.balance -= Decimal('200.00')
    a3.balance += Decimal('200.00')
    a2.save()
    a3.save()

    print("Creating Support Requests...")
    SupportRequest.objects.create(user=c1, request_type='Account Issue', description='I cannot see my latest statement.')
    SupportRequest.objects.create(user=c2, request_type='Card Replacement', description='I lost my debit card, need a new one.')

    print("Data Setup Complete!")
    print("\nCredentials:")
    print("Staff: admin / password")
    print("Customer: johndoe / password")

if __name__ == '__main__':
    setup_dummy_data()
