import os
import django
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'banking_project.settings')
django.setup()

from banking.models import User, Account, Staff, Request
from decimal import Decimal

def seed_data():
    print("Seeding database with Staff and Requests...")

    # Create 10 Staff Members
    for i in range(1, 11):
        username = f"staff_{i}"
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(
                username=username,
                email=f"staff{i}@techarmybank.com",
                password="password123",
                role="Staff",
                first_name="Staff",
                last_name=f"Member {i}"
            )
            # Staff need accounts too (to receive salaries perhaps)
            Account.objects.create(
                user=user,
                account_type="Savings",
                balance=Decimal("0.00"),
                ifsc_code="TECH0001"
            )
            # Create explicit Staff record
            Staff.objects.create(
                user=user,
                role="Staff"
            )
            print(f"Created staff member: {username}")
    
    # Create a couple dummy customers if none exist, so they can make requests
    customer_users = User.objects.filter(role="Customer")
    if not customer_users.exists():
        customer = User.objects.create_user(
            username="customer_1",
            email="cust1@gmail.com",
            password="password123",
            role="Customer",
            first_name="John",
            last_name="Doe",
            phone="555-0101",
            address="123 Main St"
        )
        Account.objects.create(user=customer, account_type="Checking", balance=Decimal("1500.00"))
        customer_users = [customer]
        print("Created mock customer.")

    # Create 5 mock Service Requests
    request_types = ['Account Issue', 'Card Replacement', 'Transaction Dispute', 'Other']
    for i in range(1, 6):
        customer = random.choice(customer_users)
        req_type = random.choice(request_types)
        Request.objects.create(
            user=customer,
            request_type=req_type,
            description=f"Mock testing request {i} regarding {req_type.lower()}.",
            status="Pending"
        )
        print(f"Created Request for {customer.username}: {req_type}")
        
    print("Seeding complete!")

if __name__ == "__main__":
    seed_data()
