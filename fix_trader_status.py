#!/usr/bin/env python
"""
Fix trader status to show proper approval buttons
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from users.models import User

def fix_trader_status():
    """Set all traders (except admin) to pending status for approval demo"""
    print("🔧 FIXING TRADER STATUS FOR APPROVAL DEMO")
    print("=" * 50)
    
    # Get all traders
    traders = User.objects.filter(role='trader')
    
    print(f"Found {traders.count()} traders")
    
    for trader in traders:
        print(f"📝 Trader: {trader.username} ({trader.email})")
        print(f"   Current status: {'Active' if trader.is_active else 'Pending'}")
        
        # Set to pending status (is_active=False) so admin can approve
        trader.is_active = False
        trader.save()
        
        print(f"   ✅ Updated to: Pending (ready for approval)")
        print()
    
    print("🎉 ALL TRADERS SET TO PENDING STATUS!")
    print("Now you can approve them from the admin panel!")
    print("=" * 50)

if __name__ == "__main__":
    fix_trader_status()
