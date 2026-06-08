import re
import json
import urllib.request
import random

# Fetch real product images from DummyJSON with User-Agent
req = urllib.request.Request(
    'https://dummyjson.com/products?limit=150', 
    headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
)
with urllib.request.urlopen(req) as response:
    data = json.loads(response.read().decode())

products = data['products']

# Group by category mapping Shoplink categories to DummyJSON categories
images_by_cat = {
    'Electronics': [p['thumbnail'] for p in products if p['category'] in ['smartphones', 'laptops', 'mobile-accessories', 'tablets']],
    'Fashion': [p['thumbnail'] for p in products if p['category'] in ['mens-shirts', 'mens-shoes', 'womens-dresses', 'womens-shoes', 'womens-bags', 'mens-watches', 'womens-watches']],
    'Beauty': [p['thumbnail'] for p in products if p['category'] in ['beauty', 'fragrances', 'skin-care']],
    'Home & Kitchen': [p['thumbnail'] for p in products if p['category'] in ['furniture', 'home-decoration', 'kitchen-accessories']],
    'Sports': [p['thumbnail'] for p in products if p['category'] in ['sports-accessories', 'motorcycle']],
    'Supermarket': [p['thumbnail'] for p in products if p['category'] in ['groceries']],
    'Other': [p['thumbnail'] for p in products]
}

# Fallbacks for empty categories
for k in images_by_cat:
    if not images_by_cat[k]:
        print(f"Fallback for {k}")
        images_by_cat[k] = images_by_cat['Other']

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    if "{'id':" in line and "'image':" in line:
        # Extract category
        cat_match = re.search(r"'category':\s*'([^']+)'", line)
        img_match = re.search(r"'image':\s*'([^']+)'", line)
        
        if cat_match and img_match:
            cat = cat_match.group(1)
            old_img = img_match.group(1)
            
            # Protect user's local images from being overwritten
            if 'f1.jpg' in old_img or 'f2.jpg' in old_img or 'f3.jpg' in old_img:
                new_lines.append(line)
                continue
            
            # Map category or use Other
            imgs = images_by_cat.get(cat, images_by_cat['Other'])
            new_img = random.choice(imgs)
            
            # Replace the old image with the new one
            line = line.replace(f"'{old_img}'", f"'{new_img}'")
            
    new_lines.append(line)

with open('app.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("Images successfully updated to realistic product thumbnails in app.py!")
