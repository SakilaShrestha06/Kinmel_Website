#!/usr/bin/env python
"""
Add Sample Products for Categories
This script adds sample products to empty categories
"""
import os
import django
from PIL import Image, ImageDraw, ImageFont
import random

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from shops.models import Product, Category, Shop, ProductImage
from django.core.files.base import ContentFile
from io import BytesIO

def create_product_image(product_name, category_name, width=400, height=300):
    """Create a sample product image"""
    # Color schemes by category
    color_schemes = {
        'Clothing': ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4'],
        'Medicine': ['#6c5ce7', '#a29bfe', '#fd79a8', '#fdcb6e'],
        'Makeup': ['#e17055', '#d63031', '#74b9ff', '#0984e3'],
        'Furniture': ['#8b4513', '#daa520', '#cd853f', '#d2691e'],
        'Sports': ['#00b894', '#00cec9', '#e84393', '#fd79a8'],
        'Food': ['#e17055', '#fdcb6e', '#6c5ce7', '#fd79a8'],
    }
    
    colors = color_schemes.get(category_name, ['#6c7b7f', '#95a5a6'])
    bg_color = random.choice(colors)
    
    # Create image
    img = Image.new('RGB', (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Add gradient effect
    for y in range(height):
        alpha = int(255 * (1 - y / height * 0.3))
        color = tuple(int(bg_color[i:i+2], 16) for i in (1, 3, 5))
        lighter_color = tuple(min(255, c + 20) for c in color)
        draw.line([(0, y), (width, y)], fill=lighter_color)
    
    # Try to use a font
    try:
        title_font = ImageFont.truetype("arial.ttf", 24)
        subtitle_font = ImageFont.truetype("arial.ttf", 16)
    except:
        title_font = ImageFont.load_default()
        subtitle_font = ImageFont.load_default()
    
    # Draw product name
    text_bbox = draw.textbbox((0, 0), product_name, font=title_font)
    text_width = text_bbox[2] - text_bbox[0]
    text_x = (width - text_width) // 2
    text_y = height // 2 - 20
    draw.text((text_x, text_y), product_name, fill='white', font=title_font)
    
    # Draw category
    cat_text = f"Category: {category_name}"
    cat_bbox = draw.textbbox((0, 0), cat_text, font=subtitle_font)
    cat_width = cat_bbox[2] - cat_bbox[0]
    cat_x = (width - cat_width) // 2
    cat_y = text_y + 40
    draw.text((cat_x, cat_y), cat_text, fill='white', font=subtitle_font)
    
    # Save to BytesIO
    img_io = BytesIO()
    img.save(img_io, format='PNG')
    img_io.seek(0)
    
    return img_io

def add_sample_products():
    """Add sample products to empty categories"""
    print("🛍️ ADDING SAMPLE PRODUCTS")
    print("=" * 50)
    
    # Get an active shop
    try:
        shop = Shop.objects.filter(is_active=True, is_approved=True).first()
        if not shop:
            print("❌ No active shops found")
            return False
        print(f"✅ Using shop: {shop.name}")
    except Exception as e:
        print(f"❌ Error finding shop: {e}")
        return False
    
    # Sample products for each category
    sample_products = {
        'Clothing': [
            {'name': 'Cotton T-Shirt', 'price': 25.99, 'description': 'Comfortable cotton t-shirt for everyday wear'},
            {'name': 'Denim Jeans', 'price': 79.99, 'description': 'Classic blue denim jeans with perfect fit'},
            {'name': 'Summer Dress', 'price': 59.99, 'description': 'Light and breezy summer dress for hot days'},
        ],
        'Medicine': [
            {'name': 'Vitamin C Tablets', 'price': 12.99, 'description': 'Essential vitamin C supplements for immunity'},
            {'name': 'Pain Relief Gel', 'price': 8.99, 'description': 'Fast-acting pain relief gel for muscle aches'},
            {'name': 'Cough Syrup', 'price': 15.99, 'description': 'Natural cough syrup for throat relief'},
        ],
        'Makeup': [
            {'name': 'Lipstick Set', 'price': 34.99, 'description': 'Long-lasting lipstick in 5 beautiful shades'},
            {'name': 'Foundation', 'price': 42.99, 'description': 'Full coverage foundation for all skin types'},
            {'name': 'Eye Shadow Palette', 'price': 28.99, 'description': '12-color eye shadow palette for stunning looks'},
        ],
        'Furniture': [
            {'name': 'Office Chair', 'price': 199.99, 'description': 'Ergonomic office chair for comfortable work'},
            {'name': 'Coffee Table', 'price': 149.99, 'description': 'Modern coffee table for your living room'},
            {'name': 'Bookshelf', 'price': 89.99, 'description': '5-tier wooden bookshelf for storage'},
        ],
        'Sports': [
            {'name': 'Yoga Mat', 'price': 29.99, 'description': 'Non-slip yoga mat for exercise and meditation'},
            {'name': 'Dumbbells Set', 'price': 79.99, 'description': 'Adjustable dumbbells for home workouts'},
            {'name': 'Running Shoes', 'price': 119.99, 'description': 'Lightweight running shoes for athletes'},
        ],
        'Food': [
            {'name': 'Organic Honey', 'price': 18.99, 'description': 'Pure organic honey from local beekeepers'},
            {'name': 'Green Tea', 'price': 12.99, 'description': 'Premium green tea leaves for health'},
            {'name': 'Protein Bars', 'price': 24.99, 'description': 'High-protein energy bars for fitness'},
        ],
    }
    
    created_count = 0
    
    for category_name, products_data in sample_products.items():
        try:
            category = Category.objects.get(name=category_name, is_active=True)
            
            # Check if category already has products
            existing_count = category.products.count()
            if existing_count > 0:
                print(f"📝 {category_name} already has {existing_count} products, skipping...")
                continue
            
            print(f"\n📦 Adding products to {category_name}:")
            
            for product_data in products_data:
                # Create product
                product = Product.objects.create(
                    name=product_data['name'],
                    description=product_data['description'],
                    price=product_data['price'],
                    stock_quantity=random.randint(10, 100),
                    category=category,
                    shop=shop,
                    is_active=True,
                    condition='new',
                    brand=f"{category_name} Brand",
                    sku=f"{category_name[:3].upper()}{random.randint(1000, 9999)}"
                )
                
                # Create product image
                img_io = create_product_image(product_data['name'], category_name)
                
                # Save product image
                product_image = ProductImage.objects.create(
                    product=product,
                    is_primary=True
                )
                
                filename = f"product_{product.id}_{product_data['name'].lower().replace(' ', '_')}.png"
                product_image.image.save(
                    filename,
                    ContentFile(img_io.getvalue()),
                    save=True
                )
                
                print(f"   ✅ Created: {product_data['name']} (${product_data['price']})")
                created_count += 1
                
        except Category.DoesNotExist:
            print(f"❌ Category '{category_name}' not found")
        except Exception as e:
            print(f"❌ Error creating products for {category_name}: {e}")
    
    print(f"\n📊 SUMMARY:")
    print(f"   ✅ Created: {created_count} new products")
    
    return True

def show_final_distribution():
    """Show final product distribution"""
    print(f"\n📊 FINAL PRODUCT DISTRIBUTION")
    print("=" * 50)
    
    categories = Category.objects.filter(is_active=True)
    total_products = Product.objects.count()
    
    print(f"Total Products: {total_products}")
    print("-" * 30)
    
    for category in categories:
        product_count = category.products.count()
        percentage = (product_count / total_products * 100) if total_products > 0 else 0
        
        print(f"{category.name}: {product_count} products ({percentage:.1f}%)")

def main():
    """Main function"""
    try:
        # Add sample products
        success = add_sample_products()
        
        if success:
            # Show final distribution
            show_final_distribution()
            
            print("\n" + "=" * 50)
            print("🎉 SAMPLE PRODUCTS ADDED!")
            print("=" * 50)
            print("\n🌐 NEXT STEPS:")
            print("1. Refresh your browser")
            print("2. Go to home page to see all categories with products")
            print("3. Click on any category to browse products")
            print("4. All categories now have sample products!")
        else:
            print("\n❌ FAILED TO ADD SAMPLE PRODUCTS!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
