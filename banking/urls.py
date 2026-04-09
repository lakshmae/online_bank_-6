from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_router, name='dashboard'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Customer
    path('customer/dashboard/', views.customer_dashboard, name='customer_dashboard'),
    path('customer/transfer/', views.transfer_view, name='transfer'),
    path('customer/transactions/', views.transactions_view, name='transactions'),
    path('customer/request/', views.request_view, name='request'),
    
    # Staff
    path('staff/dashboard/', views.staff_dashboard, name='staff_dashboard'),
    path('staff/customers/', views.staff_customers_view, name='staff_customers'),
    path('staff/customers/<int:account_id>/edit-balance/', views.edit_balance_view, name='edit_balance'),
    path('staff/transactions/', views.staff_transactions_view, name='staff_transactions'),
    path('staff/requests/', views.staff_requests_view, name='staff_requests'),
    path('staff/request/update/<int:req_id>/', views.staff_request_update, name='staff_request_update'),
    
    # Manager
    path('manager/dashboard/', views.manager_dashboard, name='manager_dashboard'),
    path('manager/staff-members/', views.manager_staff_list, name='manager_staff_list'),
    path('manager/add-staff/', views.manager_add_staff, name='manager_add_staff'),
]
