import re
import random

fashion_images = [
    "https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?w=600&h=800&fit=crop",
    "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=600&h=800&fit=crop",
    "https://images.unsplash.com/photo-1542272604-787c3835535d?w=600&h=800&fit=crop",
    "https://images.unsplash.com/photo-1539533018447-63fcce2678e3?w=600&h=800&fit=crop",
    "https://images.unsplash.com/photo-1518310383802-640c2de311b2?w=600&h=800&fit=crop",
    "https://images.unsplash.com/photo-1485968579580-b6d095142e6e?w=600&h=800&fit=crop",
    "https://images.unsplash.com/photo-1617127365659-c47fa864d8bc?w=600&h=800&fit=crop",
    "https://images.unsplash.com/photo-1583743814966-8936f5b7be1a?w=600&h=800&fit=crop",
    "https://images.unsplash.com/photo-1551107696-a4b0c5a0d9a2?w=600&h=800&fit=crop",
    "https://images.unsplash.com/photo-1608256246200-53e635b5b65f?w=600&h=800&fit=crop",
    "https://images.unsplash.com/photo-1556821840-3a63f95609a7?w=600&h=800&fit=crop",
    "https://images.unsplash.com/photo-1606107557195-0e29a4b5b4aa?w=600&h=800&fit=crop",
    "https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=600&h=800&fit=crop",
    "https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=600&h=800&fit=crop",
    "https://images.unsplash.com/photo-1503342217505-b0a15ec3261c?w=600&h=800&fit=crop"
]

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    if "'image':" in line and "dummyjson" in line:
        # Prevent replacing f1.jpg etc if user added f1.jpg through dummyjson somehow,
        # but mostly just find dummyjson links and swap to beautiful ones
        img_match = re.search(r"'image':\s*'([^']+)'", line)
        if img_match:
            old_img = img_match.group(1)
            new_img = random.choice(fashion_images)
            line = line.replace(f"'{old_img}'", f"'{new_img}'")
            
    new_lines.append(line)

with open('app.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("Restored high-end fashion Unsplash links!")
