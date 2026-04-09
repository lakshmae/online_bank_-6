import os
import django

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'banking_project.settings')
django.setup()

from banking.models import User, Account, Transaction, Staff, Request

def generate_html_dump():
    html_content = """
    <html>
    <head>
        <title>Database Insights (Raw Data Overview)</title>
        <style>
            body { font-family: Arial, sans-serif; padding: 20px; background: #fdfdfd; }
            h1 { color: #333; }
            table { border-collapse: collapse; width: 100%; margin-bottom: 30px; font-size: 14px; }
            th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
            th { background-color: #4f46e5; color: white; }
            tr:nth-child(even) { background-color: #f2f2f2; }
        </style>
    </head>
    <body>
        <h1>Database Insights / "Insides"</h1>
        <p>This is a raw output of your SQLite database tables natively.</p>
    """

    # Users Table
    html_content += "<h2>Users Table (auth_user mapped)</h2><table><tr><th>ID</th><th>Username</th><th>Email</th><th>Phone</th><th>Address</th></tr>"
    for u in User.objects.all():
        html_content += f"<tr><td>{u.id}</td><td>{u.username}</td><td>{u.email}</td><td>{u.phone}</td><td>{u.address}</td></tr>"
    html_content += "</table>"

    # Accounts Table
    html_content += "<h2>Accounts Table</h2><table><tr><th>Account Num</th><th>User</th><th>Balance</th><th>IFSC</th></tr>"
    for a in Account.objects.all():
        html_content += f"<tr><td>{a.account_number}</td><td>{a.user.username}</td><td>${a.balance}</td><td>{a.ifsc_code}</td></tr>"
    html_content += "</table>"
    
    # Explicit Staff Table
    html_content += "<h2>Staff Table (Explicit)</h2><table><tr><th>Staff ID</th><th>Linked User ID</th><th>Role</th></tr>"
    for s in Staff.objects.all():
        html_content += f"<tr><td>{s.staff_id}</td><td>{s.user.id} ({s.user.username})</td><td>{s.role}</td></tr>"
    html_content += "</table>"
    
    # Explicit Request Table
    html_content += "<h2>Request Table (Explicit)</h2><table><tr><th>Request ID</th><th>User</th><th>Type</th><th>Status</th></tr>"
    for r in Request.objects.all():
        html_content += f"<tr><td>{r.id}</td><td>{r.user.username}</td><td>{r.request_type}</td><td>{r.status}</td></tr>"
    html_content += "</table>"

    # Transactions Table
    html_content += "<h2>Transactions Table</h2><table><tr><th>ID</th><th>From</th><th>To</th><th>Amount</th><th>Date</th></tr>"
    for t in Transaction.objects.all():
        html_content += f"<tr><td>{t.id}</td><td>{t.sender.account_number}</td><td>{t.receiver.account_number}</td><td>${t.amount}</td><td>{t.date}</td></tr>"
    html_content += "</table>"

    html_content += "</body></html>"
    
    with open('DATABASE_INSIGHTS.html', 'w', encoding='utf-8') as f:
        f.write(html_content)
    print("Export created successfully.")

if __name__ == '__main__':
    generate_html_dump()
