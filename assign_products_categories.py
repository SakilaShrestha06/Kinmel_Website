#!/usr/bin/env python
"""
Assign Products to Categories
This script assigns existing products to appropriate categories
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from shops.models import Product, Category

def assign_products_to_categories():
    """Assign existing products to appropriate categories"""
    print("📦 ASSIGNING PRODUCTS TO CATEGORIES")
    print("=" * 50)
    
    # Get categories
    try:
        electronics = Category.objects.get(name='Electronics')
        medicine = Category.objects.get(name='Medicine')
        books = Category.objects.get(name='Books')
        
        print(f"✅ Found categories:")
        print(f"   📱 Electronics: {electronics.id}")
        print(f"   💊 Medicine: {medicine.id}")
        print(f"   📚 Books: {books.id}")
        
    except Category.DoesNotExist as e:
        print(f"❌ Category not found: {e}")
        return False
    
    # Product assignments based on keywords
    assignments = [
        # Electronics
        (['macbook', 'laptop', 'computer', 'phone', 'samsung', 'iphone', 'tablet', 'electronics'], electronics),
        # Medicine
        (['medicine', 'drug', 'tablet', 'capsule', 'syrup', 'health', 'medical'], medicine),
        # Books
        (['book', 'magazine', 'novel', 'guide', 'manual', 'gorkhali'], books),
    ]
    
    assigned_count = 0
    
    # Get all products
    products = Product.objects.all()
    print(f"\n📋 Processing {products.count()} products...")
    
    for product in products:
        assigned = False
        product_name_lower = product.name.lower()
        product_desc_lower = product.description.lower() if product.description else ""
        
        # Check each category assignment
        for keywords, category in assignments:
            if assigned:
                break
                
            for keyword in keywords:
                if keyword in product_name_lower or keyword in product_desc_lower:
                    if product.category != category:
                        product.category = category
                        product.save()
                        print(f"✅ Assigned '{product.name}' → {category.name}")
                        assigned_count += 1
                    else:
                        print(f"📝 '{product.name}' already in {category.name}")
                    assigned = True
                    break
        
        if not assigned and not product.category:
            # Default to Electronics for unassigned products
            product.category = electronics
            product.save()
            print(f"🔧 Default assigned '{product.name}' → Electronics")
            assigned_count += 1
    
    print(f"\n📊 ASSIGNMENT SUMMARY:")
    print(f"   ✅ Products assigned: {assigned_count}")
    
    # Show category distribution
    for category in Category.objects.filter(is_active=True):
        product_count = category.products.count()
        print(f"   📁 {category.name}: {product_count} products")
    
    return True

def show_product_distribution():
    """Show current product distribution across categories"""
    print(f"\n📊 CURRENT PRODUCT DISTRIBUTION")
    print("=" * 50)
    
    categories = Category.objects.filter(is_active=True)
    total_products = Product.objects.count()
    
    print(f"Total Products: {total_products}")
    print("-" * 30)
    
    for category in categories:
        products = category.products.all()
        percentage = (products.count() / total_products * 100) if total_products > 0 else 0
        
        print(f"{category.name}: {products.count()} products ({percentage:.1f}%)")
        
        # Show first few products in each category
        for product in products[:3]:
            print(f"   - {product.name}")
        
        if products.count() > 3:
            print(f"   ... and {products.count() - 3} more")
        
        print()

def main():
    """Main function"""
    try:
        # Show current distribution
        show_product_distribution()
        
        # Assign products to categories
        success = assign_products_to_categories()
        
        if success:
            # Show final distribution
            show_product_distribution()
            
            print("\n" + "=" * 50)
            print("🎉 PRODUCT ASSIGNMENT COMPLETE!")
            print("=" * 50)
            print("\n🌐 NEXT STEPS:")
            print("1. Refresh your browser")
            print("2. Go to home page to see categories")
            print("3. Click on any category to see products")
            print("4. Browse products by category")
        else:
            print("\n❌ PRODUCT ASSIGNMENT FAILED!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
