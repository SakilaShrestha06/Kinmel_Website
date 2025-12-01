#!/usr/bin/env python
"""
Create Test Customer Account
This script creates a test customer account for shopping cart testing
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from users.models import User
from django.contrib.auth.hashers import make_password

def create_test_customer():
    """Create a test customer account"""
    print("👤 CREATING TEST CUSTOMER ACCOUNT")
    print("=" * 50)
    
    # Customer details
    username = "testcustomer"
    email = "customer@test.com"
    password = "testpass123"
    
    try:
        # Check if customer already exists
        if User.objects.filter(username=username).exists():
            customer = User.objects.get(username=username)
            print(f"✅ Customer already exists: {username}")
        else:
            # Create new customer
            customer = User.objects.create(
                username=username,
                email=email,
                password=make_password(password),
                role='customer',
                is_active=True,
                first_name='Test',
                last_name='Customer',
                phone_number='+1234567890'
            )
            print(f"✅ Created new customer: {username}")
        
        # Update password to ensure it's correct
        customer.set_password(password)
        customer.save()
        
        print(f"\n📋 CUSTOMER ACCOUNT DETAILS:")
        print(f"   Username: {username}")
        print(f"   Email: {email}")
        print(f"   Password: {password}")
        print(f"   Role: {customer.role}")
        print(f"   Active: {customer.is_active}")
        
        print(f"\n🔗 LOGIN URL: http://127.0.0.1:8000/users/login/")
        print(f"🛒 PRODUCTS URL: http://127.0.0.1:8000/products/")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating customer: {e}")
        return False

def show_existing_users():
    """Show all existing users"""
    print("\n👥 EXISTING USERS:")
    print("-" * 50)
    
    users = User.objects.all().order_by('role', 'username')
    
    for role in ['admin', 'trader', 'customer']:
        role_users = users.filter(role=role)
        if role_users.exists():
            print(f"\n{role.upper()}S:")
            for user in role_users:
                status = "✅ Active" if user.is_active else "❌ Inactive"
                print(f"   {user.username} ({user.email}) - {status}")

def main():
    """Main function"""
    try:
        # Show existing users
        show_existing_users()
        
        # Create test customer
        success = create_test_customer()
        
        if success:
            print("\n" + "=" * 50)
            print("🎉 TEST CUSTOMER READY!")
            print("=" * 50)
            print("\n🚀 NEXT STEPS:")
            print("1. Go to http://127.0.0.1:8000/users/login/")
            print("2. Login with:")
            print("   Username: testcustomer")
            print("   Password: testpass123")
            print("3. Go to products page")
            print("4. Click 'Add to Cart' on any product")
            print("5. Test the shopping cart functionality")
            
        else:
            print("\n❌ FAILED TO CREATE TEST CUSTOMER")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
