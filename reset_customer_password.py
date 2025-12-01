#!/usr/bin/env python
"""
Reset Customer Password for Testing
This script resets customer passwords to a known value for testing
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from users.models import User

def reset_customer_passwords():
    """Reset all customer passwords to a known value"""
    print("🔑 RESETTING CUSTOMER PASSWORDS")
    print("=" * 50)
    
    # New password for all customers
    new_password = "customer123"
    
    # Get all customers
    customers = User.objects.filter(role='customer', is_active=True)
    
    if not customers.exists():
        print("❌ No active customers found!")
        return False
    
    print(f"Found {customers.count()} active customers:")
    
    for customer in customers:
        # Reset password
        customer.set_password(new_password)
        customer.save()
        
        print(f"✅ Reset password for: {customer.username} ({customer.email})")
    
    print(f"\n🎯 ALL CUSTOMER PASSWORDS RESET TO: {new_password}")
    print("\n📋 LOGIN CREDENTIALS:")
    print("-" * 30)
    
    for customer in customers:
        print(f"Username: {customer.username}")
        print(f"Email: {customer.email}")
        print(f"Password: {new_password}")
        print("-" * 30)
    
    print(f"\n🔗 LOGIN URL: http://127.0.0.1:8000/users/login/")
    print(f"🛒 PRODUCTS URL: http://127.0.0.1:8000/products/")
    
    return True

def main():
    """Main function"""
    try:
        success = reset_customer_passwords()
        
        if success:
            print("\n" + "=" * 50)
            print("🎉 CUSTOMER PASSWORDS RESET!")
            print("=" * 50)
            print("\n🚀 TESTING STEPS:")
            print("1. Go to http://127.0.0.1:8000/users/login/")
            print("2. Login with any customer account above")
            print("3. Password for all: customer123")
            print("4. Go to products page")
            print("5. Click on any product")
            print("6. Click 'Add to Cart'")
            print("7. Check cart icon in navigation")
        else:
            print("\n❌ FAILED TO RESET PASSWORDS")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
