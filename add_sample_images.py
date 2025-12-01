#!/usr/bin/env python
"""
Add Sample Images to Products and Categories
This script creates placeholder images for products and categories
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

def create_placeholder_image(text, width=400, height=400, bg_color=None):
    """Create a placeholder image with text"""
    if bg_color is None:
        # Random pastel colors
        colors = [
            '#FFB6C1', '#FFE4E1', '#E6E6FA', '#F0F8FF', '#F5FFFA',
            '#FFF8DC', '#FFFACD', '#F0FFF0', '#F8F8FF', '#FDF5E6'
        ]
        bg_color = random.choice(colors)
    
    # Create image
    img = Image.new('RGB', (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Try to use a font, fallback to default if not available
    try:
        font = ImageFont.truetype("arial.ttf", 24)
    except:
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 24)
        except:
            font = ImageFont.load_default()
    
    # Calculate text position
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    x = (width - text_width) // 2
    y = (height - text_height) // 2
    
    # Draw text
    draw.text((x, y), text, fill='#333333', font=font)
    
    # Save to BytesIO
    img_io = BytesIO()
    img.save(img_io, format='PNG')
    img_io.seek(0)
    
    return img_io

def add_images_to_categories():
    """Add placeholder images to categories"""
    print("📁 Adding images to categories...")
    
    categories = Category.objects.all()
    for category in categories:
        if not category.image:
            print(f"  Adding image to category: {category.name}")
            
            # Create placeholder image
            img_io = create_placeholder_image(category.name, 300, 200)
            
            # Save image
            filename = f"category_{category.id}_{category.name.lower().replace(' ', '_')}.png"
            category.image.save(
                filename,
                ContentFile(img_io.getvalue()),
                save=True
            )
            print(f"  ✅ Added image: {filename}")

def add_images_to_shops():
    """Add placeholder images to shops"""
    print("🏪 Adding images to shops...")

    shops = Shop.objects.all()
    for shop in shops:
        # Add logo if missing
        if not shop.logo:
            print(f"  Adding logo to shop: {shop.name}")

            # Create placeholder logo
            logo_io = create_placeholder_image(f"🏪\n{shop.name}", 300, 200)

            # Save logo
            filename = f"shop_logo_{shop.id}_{shop.name.lower().replace(' ', '_')}.png"
            shop.logo.save(
                filename,
                ContentFile(logo_io.getvalue()),
                save=True
            )
            print(f"  ✅ Added logo: {filename}")

        # Add banner if missing
        if not shop.banner:
            print(f"  Adding banner to shop: {shop.name}")

            # Create placeholder banner
            banner_io = create_placeholder_image(f"{shop.name}\nWelcome to our store!", 800, 300)

            # Save banner
            filename = f"shop_banner_{shop.id}_{shop.name.lower().replace(' ', '_')}.png"
            shop.banner.save(
                filename,
                ContentFile(banner_io.getvalue()),
                save=True
            )
            print(f"  ✅ Added banner: {filename}")

def add_images_to_products():
    """Add placeholder images to products"""
    print("📦 Adding images to products...")
    
    products = Product.objects.all()
    for product in products:
        # Check if product already has images
        if not product.images.exists():
            print(f"  Adding images to product: {product.name}")
            
            # Create 2-3 placeholder images per product
            num_images = random.randint(2, 3)
            
            for i in range(num_images):
                # Create placeholder image
                img_text = f"{product.name}\n${product.price}"
                if i > 0:
                    img_text += f"\nView {i+1}"
                
                img_io = create_placeholder_image(img_text, 400, 400)
                
                # Create ProductImage
                filename = f"product_{product.id}_{i+1}.png"
                
                product_image = ProductImage.objects.create(
                    product=product,
                    alt_text=f"{product.name} - Image {i+1}"
                )
                
                product_image.image.save(
                    filename,
                    ContentFile(img_io.getvalue()),
                    save=True
                )
                
                print(f"    ✅ Added image {i+1}: {filename}")

def create_sample_static_images():
    """Create sample static images for payment logos"""
    print("🎨 Creating static images...")
    
    # Create static directory if it doesn't exist
    static_dir = "static/images"
    os.makedirs(static_dir, exist_ok=True)
    
    # Create eSewa logo placeholder
    esewa_img = create_placeholder_image("eSewa", 200, 80, '#60c657')
    with open(f"{static_dir}/esewa-logo.png", "wb") as f:
        f.write(esewa_img.getvalue())
    print("  ✅ Created eSewa logo")
    
    # Create PayPal logo placeholder
    paypal_img = create_placeholder_image("PayPal", 200, 80, '#0070ba')
    with open(f"{static_dir}/paypal-logo.png", "wb") as f:
        f.write(paypal_img.getvalue())
    print("  ✅ Created PayPal logo")

def main():
    """Main function to add all sample images"""
    print("🖼️ ADDING SAMPLE IMAGES TO E-COMMERCE SYSTEM")
    print("=" * 60)
    
    try:
        # Create static images first
        create_sample_static_images()
        
        # Add images to categories
        add_images_to_categories()
        
        # Add images to shops
        add_images_to_shops()
        
        # Add images to products
        add_images_to_products()
        
        print("\n" + "=" * 60)
        print("🎉 ALL SAMPLE IMAGES ADDED SUCCESSFULLY!")
        print("=" * 60)
        
        # Show summary
        categories_with_images = Category.objects.exclude(image='').count()
        shops_with_logos = Shop.objects.exclude(logo='').count()
        shops_with_banners = Shop.objects.exclude(banner='').count()
        products_with_images = Product.objects.filter(images__isnull=False).distinct().count()
        
        print(f"📊 SUMMARY:")
        print(f"   📁 Categories with images: {categories_with_images}")
        print(f"   🏪 Shops with logos: {shops_with_logos}")
        print(f"   🏪 Shops with banners: {shops_with_banners}")
        print(f"   📦 Products with images: {products_with_images}")
        
        print(f"\n✅ Your e-commerce site now has beautiful placeholder images!")
        print(f"🌐 Refresh your browser to see the images.")
        
    except Exception as e:
        print(f"❌ Error adding images: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
