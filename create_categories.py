#!/usr/bin/env python
"""
Create Categories with Images
This script adds new categories and creates beautiful images for them
"""
import os
import django
from PIL import Image, ImageDraw, ImageFont

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from shops.models import Category
from django.core.files.base import ContentFile
from io import BytesIO

def create_category_image(category_name, icon, width=300, height=200):
    """Create a category image with icon and text"""
    # Category color schemes
    color_schemes = {
        'Electronics': '#1e3a8a',
        'Clothing': '#be185d', 
        'Medicine': '#059669',
        'Makeup': '#7c2d12',
        'Furniture': '#92400e',
        'Books': '#1e40af',
        'Sports': '#dc2626',
        'Food': '#16a34a',
    }
    
    # Get color or use default
    bg_color = color_schemes.get(category_name, '#6b7280')
    
    # Create image
    img = Image.new('RGB', (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Try to use a font
    try:
        title_font = ImageFont.truetype("arial.ttf", 28)
        icon_font = ImageFont.truetype("arial.ttf", 40)
    except:
        title_font = ImageFont.load_default()
        icon_font = ImageFont.load_default()
    
    # Draw icon
    icon_bbox = draw.textbbox((0, 0), icon, font=icon_font)
    icon_width = icon_bbox[2] - icon_bbox[0]
    icon_x = (width - icon_width) // 2
    icon_y = height // 3
    draw.text((icon_x, icon_y), icon, fill='white', font=icon_font)
    
    # Draw category name
    text_bbox = draw.textbbox((0, 0), category_name, font=title_font)
    text_width = text_bbox[2] - text_bbox[0]
    text_x = (width - text_width) // 2
    text_y = icon_y + 50
    draw.text((text_x, text_y), category_name, fill='white', font=title_font)
    
    # Save to BytesIO
    img_io = BytesIO()
    img.save(img_io, format='PNG')
    img_io.seek(0)
    
    return img_io

def add_categories():
    """Add new categories with images"""
    print("📁 ADDING NEW CATEGORIES")
    print("=" * 50)
    
    # Categories to add
    categories_data = [
        {'name': 'Electronics', 'description': 'Electronic devices, gadgets, and accessories', 'icon': '📱'},
        {'name': 'Clothing', 'description': 'Fashion, apparel, and accessories', 'icon': '👕'},
        {'name': 'Medicine', 'description': 'Healthcare products and medicines', 'icon': '💊'},
        {'name': 'Makeup', 'description': 'Beauty products and cosmetics', 'icon': '💄'},
        {'name': 'Furniture', 'description': 'Home and office furniture', 'icon': '🪑'},
        {'name': 'Books', 'description': 'Books, magazines, and educational materials', 'icon': '📚'},
        {'name': 'Sports', 'description': 'Sports equipment and fitness gear', 'icon': '⚽'},
        {'name': 'Food', 'description': 'Food items and beverages', 'icon': '🍎'},
    ]
    
    created_count = 0
    
    for cat_data in categories_data:
        category, created = Category.objects.get_or_create(
            name=cat_data['name'],
            defaults={
                'description': cat_data['description'],
                'is_active': True
            }
        )
        
        if created:
            print(f"✅ Created category: {cat_data['name']}")
            created_count += 1
        else:
            print(f"📝 Category exists: {cat_data['name']}")
            category.description = cat_data['description']
            category.is_active = True
        
        # Add image if missing
        if not category.image:
            print(f"   🎨 Creating image for {cat_data['name']}")
            
            # Create category image
            img_io = create_category_image(cat_data['name'], cat_data['icon'])
            
            # Save image
            filename = f"category_{cat_data['name'].lower()}.png"
            category.image.save(
                filename,
                ContentFile(img_io.getvalue()),
                save=True
            )
            print(f"   ✅ Added image: {filename}")
        
        category.save()
    
    print(f"\n📊 SUMMARY:")
    print(f"   ✅ Created: {created_count} new categories")
    print(f"   📁 Total categories: {Category.objects.count()}")

def main():
    """Main function"""
    try:
        # Add categories
        add_categories()
        
        print("\n" + "=" * 50)
        print("🎉 CATEGORIES SETUP COMPLETE!")
        print("=" * 50)
        
        # Show final summary
        categories = Category.objects.filter(is_active=True)
        print(f"\n📁 ACTIVE CATEGORIES ({categories.count()}):")
        for category in categories:
            product_count = category.products.count()
            image_status = "📷" if category.image else "❌"
            print(f"   {image_status} {category.name}: {product_count} products")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
