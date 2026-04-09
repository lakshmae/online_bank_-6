from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.contrib import messages
from .forms import CustomUserCreationForm, TransferForm, SupportRequestForm, BalanceEditForm, StaffCreationForm
from .models import Account, Transaction, Request, User, BalanceEditLog, Staff

# --- Authentication Views ---

def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Account.objects.create(user=user)
            messages.success(request, 'Successfully Registered! You can now log in.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'auth/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        role = request.POST.get('role')
        if form.is_valid():
            user = form.get_user()
            if user.role != role:
                messages.error(request, f'Account validation failed. You are not registered as {role}.')
                return redirect('login')
            login(request, user)
            messages.success(request, 'Login Successful!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid credentials provided. Please try again.')
    else:
        form = AuthenticationForm()
    return render(request, 'auth/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('login')

# --- Router View ---

@login_required
def dashboard_router(request):
    if request.user.role == 'Manager':
        return redirect('manager_dashboard')
    elif request.user.role == 'Staff':
        return redirect('staff_dashboard')
    return redirect('customer_dashboard')

# --- Customer Views ---

@login_required
def customer_dashboard(request):
    if request.user.role != 'Customer':
        return redirect('dashboard')
    account = getattr(request.user, 'account', None)
    recent_transactions = Transaction.objects.filter(sender=account) | Transaction.objects.filter(receiver=account)
    recent_transactions = recent_transactions.order_by('-date')[:5]
    
    context = {
        'account': account,
        'recent_transactions': recent_transactions,
    }
    return render(request, 'banking/customer_dashboard.html', context)

@login_required
def transfer_view(request):
    account = getattr(request.user, 'account', None)
    
    if request.method == 'POST':
        form = TransferForm(request.POST)
        if form.is_valid():
            receiver_acc_num = form.cleaned_data['receiver_account_number']
            amount = form.cleaned_data['amount']
            
            if amount <= 0:
                messages.error(request, 'Amount must be greater than zero.')
            # If user is manager, bypass balance check.
            elif request.user.role != 'Manager' and account.balance < amount:
                messages.error(request, 'Insufficient balance.')
            elif account.account_number == receiver_acc_num:
                messages.error(request, 'Cannot transfer to the same account.')
            else:
                try:
                    receiver_account = Account.objects.get(account_number=receiver_acc_num)
                    with transaction.atomic():
                        # Manager balance doesn't reduce below zero? Actually manager has 1 Billion, enough space.
                        account.balance -= amount
                        account.save(update_fields=['balance'])
                        
                        receiver_account.balance += amount
                        receiver_account.save(update_fields=['balance'])
                        
                        Transaction.objects.create(
                            sender=account,
                            receiver=receiver_account,
                            amount=amount,
                            status='Completed'
                        )
                    messages.success(request, f'Money Sent Successfully! ${amount} to {receiver_acc_num}')
                    return redirect('dashboard')
                except Account.DoesNotExist:
                    messages.error(request, 'Receiver account does not exist.')
    else:
        form = TransferForm()
        
    return render(request, 'banking/transfer.html', {'form': form, 'account': account})

@login_required
def transactions_view(request):
    account = getattr(request.user, 'account', None)
    all_transactions = Transaction.objects.filter(sender=account) | Transaction.objects.filter(receiver=account)
    all_transactions = all_transactions.order_by('-date')
    return render(request, 'banking/transactions.html', {'transactions': all_transactions})

@login_required
def request_view(request):
    if request.method == 'POST':
        form = SupportRequestForm(request.POST)
        if form.is_valid():
            req = form.save(commit=False)
            req.user = request.user
            req.save()
            messages.success(request, 'Request Submitted Successfully.')
            return redirect('dashboard')
    else:
        form = SupportRequestForm()
    
    requests = Request.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'banking/request.html', {'form': form, 'requests': requests})


# --- Staff Views ---

@login_required
def staff_dashboard(request):
    if request.user.role not in ['Staff', 'Manager']:
        return redirect('dashboard')
    
    total_customers = User.objects.filter(role='Customer').count()
    total_accounts = Account.objects.exclude(user__role='Manager').count()
    total_transactions_count = Transaction.objects.count()
    pending_requests = Request.objects.filter(status='Pending').count()
    
    context = {
        'total_customers': total_customers,
        'total_accounts': total_accounts,
        'total_transactions': total_transactions_count,
        'pending_requests': pending_requests,
    }
    return render(request, 'staff/dashboard.html', context)

@login_required
def staff_customers_view(request):
    if request.user.role not in ['Staff', 'Manager']: return redirect('dashboard')
    customers = User.objects.filter(role='Customer')
    return render(request, 'staff/customers.html', {'customers': customers})

@login_required
def staff_transactions_view(request):
    if request.user.role not in ['Staff', 'Manager']: return redirect('dashboard')
    transactions = Transaction.objects.all().order_by('-date')
    return render(request, 'staff/transactions.html', {'transactions': transactions})

@login_required
def staff_requests_view(request):
    if request.user.role not in ['Staff', 'Manager']: return redirect('dashboard')
    requests = Request.objects.all().order_by('-created_at')
    return render(request, 'staff/requests.html', {'requests': requests})

@login_required
def staff_request_update(request, req_id):
    if request.user.role not in ['Staff', 'Manager']: return redirect('dashboard')
    req = get_object_or_404(Request, id=req_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Request.STATUS_CHOICES):
            req.status = new_status
            req.save()
            messages.success(request, f"Request #{req.id} updated to {new_status}.")
    return redirect('staff_requests')

@login_required
def edit_balance_view(request, account_id):
    if request.user.role not in ['Staff', 'Manager']: return redirect('dashboard')
    account = get_object_or_404(Account, id=account_id)
    
    if account.user.username == 'techarmy':
         messages.error(request, "Cannot edit Manager balance.")
         return redirect('staff_customers')

    if request.method == 'POST':
        form = BalanceEditForm(request.POST)
        if form.is_valid():
            new_balance = form.cleaned_data['new_balance']
            reason = form.cleaned_data['reason']
            
            with transaction.atomic():
                old_balance = account.balance
                account.balance = new_balance
                account.save(update_fields=['balance'])
                
                BalanceEditLog.objects.create(
                    staff=request.user,
                    account=account,
                    old_balance=old_balance,
                    new_balance=new_balance,
                    reason=reason
                )
            messages.success(request, f"Balance updated successfully for {account.account_number}. Reason saved.")
            return redirect('staff_customers')
    else:
        form = BalanceEditForm(initial={'new_balance': account.balance})
        
    return render(request, 'staff/edit_balance.html', {'form': form, 'customer_account': account})


# --- Manager Specific Views ---

@login_required
def manager_dashboard(request):
    if request.user.role != 'Manager': return redirect('dashboard')
    return render(request, 'manager/dashboard.html')

@login_required
def manager_staff_list(request):
    if request.user.role != 'Manager': return redirect('dashboard')
    staff_members = User.objects.filter(role='Staff')
    return render(request, 'manager/staff_list.html', {'staff_members': staff_members})

@login_required
def manager_add_staff(request):
    if request.user.role != 'Manager': return redirect('dashboard')
    if request.method == 'POST':
        form = StaffCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Account.objects.create(user=user)
            Staff.objects.create(user=user, role='Staff')
            messages.success(request, f"Staff member {user.username} successfully added!")
            return redirect('manager_staff_list')
    else:
        form = StaffCreationForm()
    return render(request, 'manager/add_staff.html', {'form': form})
