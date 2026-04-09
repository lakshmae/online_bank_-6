import os
import django

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'banking_project.settings')
django.setup()

from banking.models import User, Account, Staff
from decimal import Decimal

def setup_manager():
    print("Setting up TECH ARMY Manager...")
    if not User.objects.filter(username='TECH ARMY').exists():
        manager_user = User.objects.create_user(
            username='TECH ARMY', 
            email='techarmy@fintech.com', 
            password='TECH ARMY', 
            role='Manager',
            first_name='TECH',
            last_name='ARMY'
        )
        # Create dedicated high balance account
        Account.objects.create(
            user=manager_user, 
            account_type='Checking', 
            balance=Decimal('1000000000.00'),
            ifsc_code='TECH0001'
        )
        Staff.objects.create(user=manager_user, role='Manager')
        print("TECH ARMY Manager created successfully.")
    else:
        print("TECH ARMY Manager already exists, ensuring balance is 1,000,000,000...")
        manager_user = User.objects.get(username='TECH ARMY')
        manager_user.role = 'Manager'
        manager_user.save()
        acc = manager_user.account
        acc.balance = Decimal('1000000000.00')
        acc.ifsc_code = 'TECH0001'
        acc.save()
        Staff.objects.get_or_create(user=manager_user, defaults={'role': 'Manager'})
        print("TECH ARMY Manager updated and verified.")

if __name__ == '__main__':
    setup_manager()
