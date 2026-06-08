"""
Shoplink Backend - Enterprise Flask Application
Chapter 23 System Design - E-commerce Platform
Full-scale implementation with all mandatory DSA
"""

import os
import uuid
import time
import json
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, Response
from functools import wraps, lru_cache
from werkzeug.security import generate_password_hash, check_password_hash
import requests

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'shoplink-dev-secret-change-me')
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = os.getenv('SESSION_COOKIE_SECURE', 'false').lower() == 'true'
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = int(os.getenv('STATIC_CACHE_MAX_AGE', '86400'))

PAYMENT_SERVICE_HOSTPORT = os.getenv('PAYMENT_SERVICE_HOSTPORT', 'localhost:5001')
PAYMENT_SERVICE_BASE_URL = os.getenv(
    'PAYMENT_SERVICE_BASE_URL',
    f'http://{PAYMENT_SERVICE_HOSTPORT}'.rstrip('/')
)

from dsalib import (
    HashTable, Stack, Queue, PriorityQueue, OrderProcessingQueue,
    MaxHeap, TrendingProducts, Graph, ProductRecommendationGraph,
    merge_sort, quick_sort, ProductCatalogSorter,
    Trie, ProductSearch, SearchResultRanker,
    AVLTree, ProductIndex, UserRankingTree,
    RadixTrie, EnterpriseSearchEngine,
    FlashSaleManager, VIPTierSystem, DeliveryRouteOptimizer
)

FEATURED_PRODUCT_IDS = ['SUIT001', 'SUIT002', 'SUIT003', 'SUIT004', 'LADY001', 'WEAR001', 'WOMAN001', 'WOMAN002']
NEW_ARRIVAL_IDS = ['ARR001', 'ARR002', 'ARR003', 'ARR004', 'ARR005', 'ARR006', 'ARR007', 'ARR008']


class ShoplinkEnterpriseDataStore:
    """
    Enterprise data store with all DSA implementations.
    Chapter 23: Five-Step System Design
    """
    def __init__(self):
        # Core Hash Tables - O(1) operations
        self.users = HashTable()
        self.sessions = HashTable()
        self.products = HashTable()
        self.orders = HashTable()
        self.sellers = HashTable()
        self.delivery_agents = HashTable()
        
        # User data structures
        self.cart_history = {}
        self.browse_history = {}
        self.wishlists = {}
        self.addresses = {}
        
        # Order processing - Queue based
        self.order_queue = OrderProcessingQueue()
        
        # Trending - Heap based
        self.trending = TrendingProducts(k=100)
        
        # Recommendations - Graph based
        self.recommendation_graph = ProductRecommendationGraph()
        
        # Search - Trie based
        self.product_search = ProductSearch()
        self.enterprise_search = EnterpriseSearchEngine()
        
        # Price indexing - AVL Tree
        self.price_index = ProductIndex()
        
        # User ranking - AVL Tree
        self.user_rankings = UserRankingTree()
        
        # Flash sale system - Priority Queue
        self.flash_sales = FlashSaleManager()
        
        # VIP System
        self.vip_system = VIPTierSystem()
        
        # Delivery optimization
        self.delivery_optimizer = DeliveryRouteOptimizer()
        
        self._initialize_enterprise_data()
    
    def _initialize_enterprise_data(self):
        """Initialize with genuine clothing products across all categories"""
        sample_products = [
            # Suits
            {'id': 'SUIT001', 'name': 'Cartoon Astronaut T-Shirt', 'category': 'Shirts', 'brand': 'adidas', 'price': 1299, 'rating': 4.9, 'description': 'Playful print shirt with a bright summer-ready finish.', 'image': '/static/images/t1.jpg', 'stock': 15, 'views': 1200, 'sales': 450},
            {'id': 'SUIT002', 'name': 'Tropical Leaf T-Shirt', 'category': 'Shirts', 'brand': 'adidas', 'price': 1399, 'rating': 4.8, 'description': 'Soft floral leaf print that matches the clean featured card style.', 'image': '/static/images/t2.jpg', 'stock': 12, 'views': 950, 'sales': 320},
            {'id': 'SUIT003', 'name': 'Vintage Garden T-Shirt', 'category': 'Shirts', 'brand': 'adidas', 'price': 1499, 'rating': 4.9, 'description': 'Warm floral print shirt with an easy casual silhouette.', 'image': '/static/images/t3.jpg', 'stock': 8, 'views': 1500, 'sales': 550},
            {'id': 'SUIT004', 'name': 'Soft Blossom T-Shirt', 'category': 'Shirts', 'brand': 'adidas', 'price': 1349, 'rating': 4.7, 'description': 'Light blossom print shirt designed for a crisp storefront lineup.', 'image': '/static/images/t4.jpg', 'stock': 10, 'views': 800, 'sales': 210},
            {'id': 'SUIT005', 'name': 'Classic Tan Business Suit', 'category': 'Suits', 'brand': 'Shoplink Premium', 'price': 12999, 'rating': 4.6, 'description': 'The essential tan suit for every professional.', 'image': '/static/images/suit_tan.jpg', 'stock': 20, 'views': 700, 'sales': 400},
            {'id': 'SUIT006', 'name': 'Royal Blue Slim Fit Suit', 'category': 'Suits', 'brand': 'Shoplink Premium', 'price': 14999, 'rating': 4.9, 'description': 'Elegant royal blue suit for formal occasions.', 'image': '/static/images/suit_royal_blue.jpg', 'stock': 15, 'views': 1200, 'sales': 450},
            {'id': 'SUIT007', 'name': 'Burgundy Executive Suit', 'category': 'Suits', 'brand': 'Shoplink Premium', 'price': 16999, 'rating': 4.8, 'description': 'Sharp burgundy suit with premium lining.', 'image': '/static/images/suit_burgundy.jpg', 'stock': 12, 'views': 950, 'sales': 320},
            {'id': 'SUIT008', 'name': 'Classic White Wedding Suit', 'category': 'Suits', 'brand': 'Shoplink Premium', 'price': 18999, 'rating': 4.9, 'description': 'Pristine white suit for your special day.', 'image': '/static/images/suit_white.jpg', 'stock': 8, 'views': 1500, 'sales': 550},
            {'id': 'SUIT009', 'name': 'Dark Green Modern Suit', 'category': 'Suits', 'brand': 'Shoplink Premium', 'price': 15999, 'rating': 4.7, 'description': 'Modern dark green cut for a unique look.', 'image': '/static/images/suit_dark_green.jpg', 'stock': 10, 'views': 800, 'sales': 210},

            # Lady Sets
            {'id': 'LADY001', 'name': 'Pink Chic Lady Set', 'category': 'Lady Sets', 'brand': 'Shoplink Her', 'price': 3499, 'rating': 4.8, 'description': 'Vibrant pink two-piece set for a bold look.', 'image': '/static/images/lady_set_pink.jpg', 'stock': 25, 'views': 2500, 'sales': 1200},
            {'id': 'LADY002', 'name': 'Blue Elegance Lady Set', 'category': 'Lady Sets', 'brand': 'Shoplink Her', 'price': 3299, 'rating': 4.7, 'description': 'Smooth blue fabric with elegant tailoring.', 'image': '/static/images/lady_set_blue.jpg', 'stock': 30, 'views': 1800, 'sales': 850},
            {'id': 'LADY003', 'name': 'Cream Luxury Lady Set', 'category': 'Lady Sets', 'brand': 'Shoplink Her', 'price': 4299, 'rating': 4.9, 'description': 'Premium cream set for high-end events.', 'image': '/static/images/lady_set_cream.jpg', 'stock': 15, 'views': 3000, 'sales': 1500},
            {'id': 'LADY004', 'name': 'Sage Minimalist Lady Set', 'category': 'Lady Sets', 'brand': 'Shoplink Her', 'price': 3199, 'rating': 4.6, 'description': 'Minimalist sage green set for daily wear.', 'image': '/static/images/lady_set_sage.jpg', 'stock': 20, 'views': 1200, 'sales': 600},
            {'id': 'LADY005', 'name': 'Midnight Black Lady Set', 'category': 'Lady Sets', 'brand': 'Shoplink Her', 'price': 3899, 'rating': 4.8, 'description': 'The classic black set that never goes out of style.', 'image': '/static/images/lady_set_black.jpg', 'stock': 40, 'views': 4500, 'sales': 2200},

            # Men Sets
            {'id': 'MEN001', 'name': 'Maroon Urban Men Set', 'category': 'Men Sets', 'brand': 'Shoplink Him', 'price': 3499, 'rating': 4.5, 'description': 'Comfortable maroon two-piece urban set.', 'image': '/static/images/men_set_maroon.jpg', 'stock': 50, 'views': 1500, 'sales': 750},
            {'id': 'MEN002', 'name': 'Olive Field Men Set', 'category': 'Men Sets', 'brand': 'Shoplink Him', 'price': 3299, 'rating': 4.4, 'description': 'Rugged olive green set for the outdoors.', 'image': '/static/images/men_set_olive.jpg', 'stock': 45, 'views': 1100, 'sales': 520},
            {'id': 'MEN003', 'name': 'Sunshine Yellow Men Set', 'category': 'Men Sets', 'brand': 'Shoplink Him', 'price': 3099, 'rating': 4.3, 'description': 'Bright yellow set for summer vibes.', 'image': '/static/images/men_set_yellow.jpg', 'stock': 35, 'views': 900, 'sales': 310},
            {'id': 'MEN004', 'name': 'Classic Black Men Set', 'category': 'Men Sets', 'brand': 'Shoplink Him', 'price': 3799, 'rating': 4.6, 'description': 'Sleek black set for casual evenings.', 'image': '/static/images/men_set_black.jpg', 'stock': 60, 'views': 2200, 'sales': 980},

            # Casual & Collection
            {'id': 'WEAR001', 'name': 'Runway Layered Fashion Set', 'category': 'Fashion', 'brand': 'Shoplink Studio', 'price': 4499, 'rating': 4.7, 'description': 'High-quality fashion set from our latest collection.', 'image': '/static/images/wear_3.jpg', 'stock': 100, 'views': 5000, 'sales': 2400},
            {'id': 'WEAR002', 'name': 'Modern Streetwear Jacket', 'category': 'Fashion', 'brand': 'Shoplink Studio', 'price': 5299, 'rating': 4.8, 'description': 'Stylish jacket for a polished street-fashion look.', 'image': '/static/images/wear_4.jpg', 'stock': 60, 'views': 3000, 'sales': 1200},
            {'id': 'WOMAN001', 'name': 'Summer Floral Dress', 'category': 'Fashion', 'brand': 'Shoplink Woman', 'price': 3499, 'rating': 4.8, 'description': 'Light and airy floral dress for summer days.', 'image': '/static/images/woman_3.jpg', 'stock': 80, 'views': 4200, 'sales': 1800},
            {'id': 'WOMAN002', 'name': 'Elegant Evening Gown', 'category': 'Fashion', 'brand': 'Shoplink Woman', 'price': 7999, 'rating': 4.9, 'description': 'Full-length gown for formal evening events.', 'image': '/static/images/woman_4.jpg', 'stock': 20, 'views': 5500, 'sales': 800},
            {'id': 'WOMAN003', 'name': 'Soft Neutral Day Dress', 'category': 'Fashion', 'brand': 'Shoplink Woman', 'price': 3999, 'rating': 4.7, 'description': 'Relaxed fashion dress with a clean boutique finish.', 'image': '/static/images/woman_5.jpg', 'stock': 22, 'views': 2600, 'sales': 980},
            {'id': 'WEAR003', 'name': 'Signature Casual Fit', 'category': 'Fashion', 'brand': 'Shoplink Studio', 'price': 4199, 'rating': 4.7, 'description': 'Balanced everyday fashion look with premium detailing.', 'image': '/static/images/wear_5.jpg', 'stock': 40, 'views': 2800, 'sales': 1140},
            {'id': 'WEAR004', 'name': 'Relaxed Weekend Layer', 'category': 'Fashion', 'brand': 'Shoplink Studio', 'price': 3899, 'rating': 4.6, 'description': 'Easy fashion layer with a soft relaxed silhouette.', 'image': '/static/images/wear_1.jpg', 'stock': 34, 'views': 2200, 'sales': 930},
            {'id': 'WEAR005', 'name': 'Metro Casual Jacket', 'category': 'Fashion', 'brand': 'Shoplink Studio', 'price': 5499, 'rating': 4.7, 'description': 'Clean urban jacket designed for everyday styling.', 'image': '/static/images/wear_2.jpg', 'stock': 28, 'views': 2400, 'sales': 1010},
            {'id': 'GIRL001', 'name': 'Princess Pink Party Dress', 'category': 'Kids', 'brand': 'Shoplink Kids', 'price': 1899, 'rating': 4.9, 'description': 'Adorable party dress for your little princess.', 'image': '/static/images/girl_1.jpg', 'stock': 40, 'views': 6000, 'sales': 3500},
            {'id': 'GIRL002', 'name': 'Garden Bloom Kids Dress', 'category': 'Kids', 'brand': 'Shoplink Kids', 'price': 1699, 'rating': 4.7, 'description': 'Playful floral dress made for bright family moments.', 'image': '/static/images/girl_2.jpg', 'stock': 32, 'views': 2600, 'sales': 1220},
            {'id': 'GIRL003', 'name': 'Little Star Occasion Dress', 'category': 'Kids', 'brand': 'Shoplink Kids', 'price': 2099, 'rating': 4.8, 'description': 'Special-occasion dress with a polished boutique finish.', 'image': '/static/images/girl_3.jpg', 'stock': 24, 'views': 2100, 'sales': 980},
            {'id': 'MUM001', 'name': 'Sophisticated Mum Set', 'category': 'Maternity', 'brand': 'Shoplink Family', 'price': 3299, 'rating': 4.7, 'description': 'Comfortable yet sophisticated set for mothers.', 'image': '/static/images/mum_1.jpg', 'stock': 25, 'views': 1500, 'sales': 620},
            {'id': 'MUM002', 'name': 'Soft Grace Maternity Set', 'category': 'Maternity', 'brand': 'Shoplink Family', 'price': 2999, 'rating': 4.8, 'description': 'Comfort-first maternity set with an elevated everyday look.', 'image': '/static/images/mum_2.jpg', 'stock': 20, 'views': 1420, 'sales': 590},
            {'id': 'WOMAN004', 'name': 'Classic Satin Evening Dress', 'category': 'Fashion', 'brand': 'Shoplink Woman', 'price': 7499, 'rating': 4.8, 'description': 'Elegant evening dress with a refined statement drape.', 'image': '/static/images/woman_1.jpg', 'stock': 18, 'views': 3100, 'sales': 880},
            {'id': 'WOMAN005', 'name': 'Midnight Luxe Gown', 'category': 'Fashion', 'brand': 'Shoplink Woman', 'price': 8499, 'rating': 4.9, 'description': 'Premium gown tailored for standout formal styling.', 'image': '/static/images/woman_2.jpg', 'stock': 14, 'views': 3600, 'sales': 920},

            # New Arrivals
            {'id': 'ARR001', 'name': 'Skyline Oxford Shirt', 'category': 'Shirts', 'brand': 'adidas', 'price': 1599, 'rating': 4.8, 'description': 'Lightweight blue shirt with a fresh everyday finish.', 'image': '/static/images/y1.jpg', 'stock': 18, 'views': 1400, 'sales': 510},
            {'id': 'ARR002', 'name': 'Charcoal Button-Down Shirt', 'category': 'Shirts', 'brand': 'adidas', 'price': 1699, 'rating': 4.7, 'description': 'Smart charcoal shirt tailored for a polished casual look.', 'image': '/static/images/y2.jpg', 'stock': 16, 'views': 1320, 'sales': 470},
            {'id': 'ARR003', 'name': 'Minimal White Shirt', 'category': 'Shirts', 'brand': 'adidas', 'price': 1499, 'rating': 4.9, 'description': 'Clean white shirt with a soft premium drape.', 'image': '/static/images/y3.jpg', 'stock': 20, 'views': 1650, 'sales': 620},
            {'id': 'ARR004', 'name': 'Desert Print Shirt', 'category': 'Shirts', 'brand': 'adidas', 'price': 1599, 'rating': 4.7, 'description': 'Printed short-sleeve shirt with a crisp summer feel.', 'image': '/static/images/fabric_1.jpg', 'stock': 15, 'views': 1190, 'sales': 430},
            {'id': 'ARR005', 'name': 'Studio Texture Shirt', 'category': 'Shirts', 'brand': 'adidas', 'price': 1799, 'rating': 4.8, 'description': 'Fashion-forward shirt with refined texture and structure.', 'image': '/static/images/fabric_2.jpg', 'stock': 13, 'views': 1250, 'sales': 440},
            {'id': 'ARR006', 'name': 'Soft Pattern Resort Shirt', 'category': 'Shirts', 'brand': 'adidas', 'price': 1549, 'rating': 4.6, 'description': 'Relaxed patterned shirt designed for easy seasonal styling.', 'image': '/static/images/fabric_3.jpg', 'stock': 17, 'views': 980, 'sales': 360},
            {'id': 'ARR007', 'name': 'Modern Tailored Layer', 'category': 'Fashion', 'brand': 'Shoplink Studio', 'price': 4999, 'rating': 4.8, 'description': 'Sharp fashion layer with a modern editorial silhouette.', 'image': '/static/images/collection_2.jpg', 'stock': 14, 'views': 1750, 'sales': 530},
            {'id': 'ARR008', 'name': 'Signature Editorial Set', 'category': 'Fashion', 'brand': 'Shoplink Studio', 'price': 5799, 'rating': 4.9, 'description': 'Premium boutique set for a standout new-arrivals finish.', 'image': '/static/images/collection_3.jpg', 'stock': 12, 'views': 1880, 'sales': 610},
        ]
        
        # Index all products
        for product in sample_products:
            self.products.insert(product['id'], product)
            self.product_search.index_product(product)
            self.enterprise_search.index_product(product)
            self.price_index.index_product(product)
            
            # Track trending
            for _ in range(product['views'] // 10):
                self.trending.record_view(product['id'])
            for _ in range(product['sales'] // 5):
                self.trending.record_purchase(product['id'])
            
            # Update user ranking
            self.user_rankings.update_user_score(f"user_{product['id']}", product['sales'])
        
        # Build recommendation graph
        recommendations = [
            ('SUIT001', 'SUIT002'), ('SUIT001', 'SUIT003'), ('SUIT004', 'SUIT005'),
            ('LADY001', 'LADY003'), ('LADY001', 'LADY005'),
            ('MEN001', 'MEN004'), ('MEN001', 'MEN002'),
            ('WOMAN001', 'WEAR001'), ('GIRL001', 'WOMAN001'),
        ]
        
        for p1, p2 in recommendations:
            self.recommendation_graph.add_product_relationship(p1, p2, weight=1)
        
        # Setup flash sales for clothing
        self.flash_sales.create_flash_sale(
            'SUIT001', 15500, 12000, 5,
            datetime.now().timestamp(), 
            (datetime.now() + timedelta(hours=24)).timestamp()
        )
        
        # Initialize delivery network
        self._setup_delivery_network()
    
    def _setup_delivery_network(self):
        """Setup delivery route optimization"""
        locations = {
            'warehouse_main': (0, 0),
            'warehouse_north': (50, 50),
            'warehouse_south': (-30, -20),
            'warehouse_east': (40, -10),
            'warehouse_west': (-20, 30),
            'city_center': (10, 10),
            'north_district': (30, 40),
            'south_district': (-20, -15),
            'east_district': (35, -5),
            'west_district': (-15, 25),
        }
        
        for loc, coords in locations.items():
            self.delivery_optimizer.add_location(loc, coords)
        
        routes = [
            ('warehouse_main', 'city_center', 15),
            ('warehouse_main', 'warehouse_north', 40),
            ('warehouse_main', 'warehouse_south', 35),
            ('city_center', 'north_district', 20),
            ('city_center', 'south_district', 25),
            ('city_center', 'east_district', 18),
            ('city_center', 'west_district', 22),
            ('warehouse_north', 'north_district', 25),
            ('warehouse_south', 'south_district', 20),
        ]
        
        for from_loc, to_loc, distance in routes:
            self.delivery_optimizer.add_route(from_loc, to_loc, distance)


data_store = ShoplinkEnterpriseDataStore()


CATEGORY_PROFILES = {
    'Shirts': {
        'sizes': ['S', 'M', 'L', 'XL', 'XXL'],
        'colors': [
            {'name': 'Cloud White', 'hex': '#f4f1ea'},
            {'name': 'Ocean Blue', 'hex': '#4b6f8f'},
            {'name': 'Stone Grey', 'hex': '#8b9099'},
            {'name': 'Night Black', 'hex': '#1f2329'},
        ],
        'material': 'breathable cotton blend',
        'fit': 'tailored regular fit',
        'occasion': 'smart-casual dressing',
        'care': 'Machine wash cold and hang dry for the best finish.',
        'finish': 'soft-touch drape',
    },
    'Suits': {
        'sizes': ['38', '40', '42', '44', '46', '48'],
        'colors': [
            {'name': 'Midnight Navy', 'hex': '#22324a'},
            {'name': 'Stone Taupe', 'hex': '#a68c6d'},
            {'name': 'Charcoal', 'hex': '#44474d'},
            {'name': 'Wine', 'hex': '#6d2335'},
        ],
        'material': 'structured suiting fabric',
        'fit': 'sharp modern silhouette',
        'occasion': 'formal events and executive wear',
        'care': 'Dry clean only to preserve the structure and lining.',
        'finish': 'clean premium tailoring',
    },
    'Lady Sets': {
        'sizes': ['XS', 'S', 'M', 'L', 'XL'],
        'colors': [
            {'name': 'Blush Rose', 'hex': '#d98ca6'},
            {'name': 'Soft Cream', 'hex': '#efe3cf'},
            {'name': 'Sage Mist', 'hex': '#9eb5a2'},
            {'name': 'Midnight Noir', 'hex': '#2c2a32'},
        ],
        'material': 'silky premium crepe',
        'fit': 'easy elegant fit',
        'occasion': 'polished daytime and evening styling',
        'care': 'Hand wash or gentle cycle and steam lightly before wear.',
        'finish': 'fluid premium movement',
    },
    'Men Sets': {
        'sizes': ['S', 'M', 'L', 'XL', 'XXL'],
        'colors': [
            {'name': 'Urban Black', 'hex': '#202329'},
            {'name': 'Olive Field', 'hex': '#717b52'},
            {'name': 'Deep Maroon', 'hex': '#6f3039'},
            {'name': 'Sand', 'hex': '#c0ab87'},
        ],
        'material': 'soft-weight woven blend',
        'fit': 'relaxed coordinated fit',
        'occasion': 'everyday city wear',
        'care': 'Machine wash cold and iron on low heat.',
        'finish': 'clean everyday structure',
    },
    'Fashion': {
        'sizes': ['XS', 'S', 'M', 'L', 'XL'],
        'colors': [
            {'name': 'Pearl', 'hex': '#f1ece5'},
            {'name': 'Slate', 'hex': '#69707b'},
            {'name': 'Cocoa', 'hex': '#8f6a51'},
            {'name': 'Noir', 'hex': '#1f1f22'},
        ],
        'material': 'premium fashion-weight textile',
        'fit': 'refined contemporary cut',
        'occasion': 'statement dressing',
        'care': 'Gentle wash with similar colours and reshape while damp.',
        'finish': 'editorial boutique finish',
    },
    'Kids': {
        'sizes': ['2-3Y', '4-5Y', '6-7Y', '8-9Y'],
        'colors': [
            {'name': 'Petal Pink', 'hex': '#f2a3bf'},
            {'name': 'Sky Blue', 'hex': '#8eb4db'},
            {'name': 'Sunshine', 'hex': '#f2c34b'},
            {'name': 'Ivory', 'hex': '#f7f1e3'},
        ],
        'material': 'soft skin-friendly fabric',
        'fit': 'comfortable easy movement fit',
        'occasion': 'special moments and everyday comfort',
        'care': 'Gentle wash and low heat ironing recommended.',
        'finish': 'playful polished finish',
    },
    'Maternity': {
        'sizes': ['XS', 'S', 'M', 'L', 'XL', 'XXL'],
        'colors': [
            {'name': 'Powder Blue', 'hex': '#b8cadc'},
            {'name': 'Soft Rose', 'hex': '#d7b2c6'},
            {'name': 'Warm Sand', 'hex': '#d8c2a2'},
            {'name': 'Berry', 'hex': '#8b375d'},
        ],
        'material': 'comfort-stretch premium fabric',
        'fit': 'flowing comfort-first silhouette',
        'occasion': 'elevated daily wear',
        'care': 'Cold gentle wash and line dry to keep the fabric soft.',
        'finish': 'soft drape and breathable comfort',
    },
}


def build_enriched_product(product):
    enriched = dict(product)
    category = enriched.get('category', 'Fashion')
    profile = CATEGORY_PROFILES.get(category, CATEGORY_PROFILES['Fashion'])
    same_category = [
        p.get('image') for p in data_store.products.values()
        if p.get('category') == category and p.get('id') != enriched.get('id') and p.get('image')
    ]

    gallery = []
    for image in [enriched.get('image'), *same_category]:
        if image and image not in gallery:
            gallery.append(image)
        if len(gallery) == 4:
            break

    review_count = max(64, int(enriched.get('sales', 0) * 0.22 + enriched.get('views', 0) * 0.05))
    stock = enriched.get('stock', 0)

    enriched.update({
        'review_count': review_count,
        'available_sizes': profile['sizes'],
        'color_options': profile['colors'],
        'gallery': gallery,
        'material': profile['material'],
        'fit': profile['fit'],
        'occasion': profile['occasion'],
        'care': profile['care'],
        'sku': enriched.get('id'),
        'stock_note': f"Only {stock} pieces ready for immediate dispatch." if stock <= 20 else f"In stock with {stock} pieces available for this drop.",
        'delivery_note': 'Free Nairobi delivery on qualifying orders and express dispatch available countrywide.',
        'size_guide': 'Choose your usual size for a standard fit. Size up for a more relaxed silhouette.',
        'highlights': [
            f"{profile['material'].capitalize()} with a {profile['finish']}.",
            f"{profile['fit'].capitalize()} tailored for {profile['occasion']}.",
            f"Carefully finished by {enriched.get('brand', 'Shoplink')} for a premium wardrobe feel.",
        ],
        'detail_sections': [
            {
                'title': 'Why You Will Love It',
                'body': f"{enriched.get('description', '')} This piece is designed to feel polished the moment you put it on, while still staying easy to style throughout the week.",
            },
            {
                'title': 'Fabric And Feel',
                'body': f"Built with {profile['material']}, this product delivers a {profile['finish']} that looks refined on the body and photographs beautifully in natural light.",
            },
            {
                'title': 'Fit And Styling',
                'body': f"The {profile['fit']} makes it ideal for {profile['occasion']}. Pair it with clean accessories and a structured shoe for the full Shoplink finish.",
            },
        ],
        'specs': [
            {'label': 'Material', 'value': profile['material'].title()},
            {'label': 'Fit', 'value': profile['fit'].title()},
            {'label': 'Occasion', 'value': profile['occasion'].title()},
            {'label': 'Care', 'value': profile['care']},
            {'label': 'SKU', 'value': enriched.get('id')},
        ],
    })
    return enriched


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function


def clone_product(product):
    return dict(product) if product else None


def get_products_by_ids(product_ids):
    products = []
    for product_id in product_ids:
        product = data_store.products.search(product_id)
        if product:
            products.append(clone_product(product))
    return products


@lru_cache(maxsize=64)
def get_cached_products(category=None, sort_by='name', ascending=True):
    all_products = [clone_product(product) for product in data_store.products.values()]

    if category and category != 'All':
        all_products = [p for p in all_products if p.get('category') == category]

    sorter = ProductCatalogSorter(all_products)
    return sorter.sort_by(sort_by, ascending)


@app.after_request
def apply_performance_headers(response):
    if request.path.startswith('/static/'):
        response.headers['Cache-Control'] = f"public, max-age={app.config['SEND_FILE_MAX_AGE_DEFAULT']}"
    elif request.path.startswith('/api/products') or request.path.startswith('/api/categories'):
        response.headers['Cache-Control'] = 'public, max-age=60'
    elif request.path == '/':
        response.headers['Cache-Control'] = 'public, max-age=60'
    return response


@app.route('/')
def index():
    return render_template(
        'index.html',
        featured_products=get_products_by_ids(FEATURED_PRODUCT_IDS),
        new_arrival_products=get_products_by_ids(NEW_ARRIVAL_IDS),
    )


@app.route('/shop')
def shop():
    return render_template('shop.html')


@app.route('/product/<product_id>')
def single_product(product_id):
    # In a real app we would fetch the product details
    # For now, just rendering the template as requested
    return render_template('sproduct.html', product_id=product_id)


@app.route('/blog')
def blog():
    return render_template('blog.html')


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/contact')
def contact():
    return render_template('contact.html')


@app.route('/cart')
def cart():
    return render_template('cart.html')


@app.route('/health')
def health_check():
    return jsonify({
        'status': 'ok',
        'service': 'shoplink-web',
        'timestamp': datetime.now().isoformat()
    })


def _proxy_payment_request(path: str):
    target_url = f"{PAYMENT_SERVICE_BASE_URL}{path}"
    headers = {}
    content_type = request.headers.get('Content-Type')
    if content_type:
        headers['Content-Type'] = content_type

    try:
        upstream_response = requests.request(
            method=request.method,
            url=target_url,
            params=request.args,
            json=request.get_json(silent=True),
            data=None if request.is_json else request.get_data(),
            headers=headers,
            timeout=30
        )
    except requests.RequestException as exc:
        return jsonify({
            'success': False,
            'error': 'Payment service is unavailable',
            'details': str(exc)
        }), 503

    excluded_headers = {'content-encoding', 'content-length', 'transfer-encoding', 'connection'}
    response_headers = [
        (name, value)
        for name, value in upstream_response.headers.items()
        if name.lower() not in excluded_headers
    ]

    return Response(
        upstream_response.content,
        status=upstream_response.status_code,
        headers=response_headers
    )


@app.route('/api/payment/token', methods=['GET'])
@app.route('/api/payment/stkpush', methods=['POST'])
@app.route('/api/payment/status', methods=['POST'])
@app.route('/api/payment/callback', methods=['POST'])
@app.route('/api/payment/transactions', methods=['GET'])
@app.route('/api/payment/health', methods=['GET'])
def payment_proxy():
    proxied_path = request.path.replace('/api/payment', '', 1)
    if not proxied_path:
        proxied_path = '/'
    return _proxy_payment_request(proxied_path)


# ============== PRODUCT APIs ==============

@app.route('/api/products')
def get_products():
    category = request.args.get('category')
    sort_by = request.args.get('sort', 'name')
    ascending = request.args.get('asc', 'true').lower() == 'true'

    sorted_products = get_cached_products(category, sort_by, ascending)

    return jsonify([clone_product(product) for product in sorted_products])


@app.route('/api/product/<product_id>')
def get_product(product_id):
    product = data_store.products.search(product_id)
    if product:
        data_store.trending.record_view(product_id)
        return jsonify(build_enriched_product(product))
    return jsonify({'error': 'Product not found'})


@app.route('/api/search')
def search_products():
    query = request.args.get('q', '')
    
    if not query:
        return jsonify({'results': [], 'suggestions': []})
    
    suggestions = data_store.product_search.search_autocomplete(query, 5)
    product_ids = data_store.product_search.search_by_prefix(query, 20)
    
    results = []
    for pid in product_ids:
        product = data_store.products.search(pid)
        if product:
            results.append(clone_product(product))
    
    return jsonify({'results': results, 'suggestions': suggestions})


@app.route('/api/trending')
def get_trending():
    trending = data_store.trending.get_top_k(20)
    products = []
    for product_id, score in trending:
        product = data_store.products.search(product_id)
        if product:
            product_data = clone_product(product)
            product_data['score'] = score
            products.append(product_data)
    return jsonify(products)


@app.route('/api/recommendations/<product_id>')
def get_recommendations(product_id):
    related = data_store.recommendation_graph.get_also_bought(product_id, 6)
    products = []
    for pid, weight in related:
        product = data_store.products.search(pid)
        if product:
            products.append(clone_product(product))
    return jsonify(products)


@app.route('/api/flash-sales')
def get_flash_sales():
    sales = data_store.flash_sales.get_active_sales()
    results = []
    for sale in sales:
        product = data_store.products.search(sale.product_id)
        if product:
            results.append({
                'product': product,
                'sale_price': sale.sale_price,
                'discount': sale.discount_percent(),
                'stock_remaining': sale.quantity - sale.sold,
                'total_stock': sale.quantity
            })
    return jsonify(results)


@app.route('/api/categories')
def get_categories():
    products = data_store.products.values()
    categories = list(set(p.get('category', 'Other') for p in products))
    categories.sort()
    return jsonify(categories)


@app.route('/api/price-range/<min_price>/<max_price>')
def price_range_query(min_price, max_price):
    products = data_store.price_index.search_by_price_range(float(min_price), float(max_price))
    return jsonify(products)


# ============== USER APIs ==============

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json or {}
    username = data.get('username', '').strip()
    password = data.get('password', '')
    email = data.get('email', '').strip()
    role = data.get('role', 'customer')
    
    if not username or not password or not email:
        return jsonify({'error': 'Missing required fields'}), 400

    if len(password) < 8:
        return jsonify({'error': 'Password must be at least 8 characters'}), 400
    
    if data_store.users.search(username):
        return jsonify({'error': 'Username already exists'}), 400
    
    user_id = str(uuid.uuid4())
    user_data = {
        'id': user_id,
        'username': username,
        'email': email,
        'password_hash': generate_password_hash(password),
        'role': role,
        'vip_tier': 'bronze',
        'points': 0,
        'created_at': datetime.now().isoformat()
    }
    
    data_store.users.insert(username, user_data)
    data_store.vip_system.set_user_tier(username, 'bronze')
    
    session['user_id'] = user_id
    session['username'] = username
    
    return jsonify({
        'message': 'Registration successful',
        'user': {'username': username, 'email': email, 'role': role, 'vip_tier': 'bronze'}
    })


@app.route('/api/login', methods=['POST'])
def login():
    data = request.json or {}
    username = data.get('username', '').strip()
    password = data.get('password', '')
    
    user = data_store.users.search(username)
    
    stored_hash = user.get('password_hash') if user else None

    if not user or not stored_hash or not check_password_hash(stored_hash, password):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    session['user_id'] = user['id']
    session['username'] = username
    session['role'] = user.get('role', 'customer')
    
    vip_tier = data_store.vip_system.get_user_tier(username)
    points = data_store.vip_system.get_points(username)
    
    return jsonify({
        'message': 'Login successful',
        'user': {
            'username': username, 
            'email': user.get('email'),
            'role': user.get('role', 'customer'),
            'vip_tier': vip_tier,
            'points': points
        }
    })


@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logged out successfully'})


@app.route('/api/session')
def get_session():
    if 'username' in session:
        username = session['username']
        user = data_store.users.search(username)
        vip_tier = data_store.vip_system.get_user_tier(username)
        points = data_store.vip_system.get_points(username)
        
        return jsonify({
            'logged_in': True, 
            'username': username,
            'role': session.get('role', 'customer'),
            'vip_tier': vip_tier,
            'points': points
        })
    return jsonify({'logged_in': False})


# ============== CART APIs ==============

@app.route('/api/cart', methods=['GET'])
@login_required
def get_cart():
    username = session.get('username')
    cart = data_store.cart_history.get(username, [])
    return jsonify(cart)


@app.route('/api/cart/add', methods=['POST'])
@login_required
def add_to_cart():
    username = session.get('username')
    data = request.json or {}
    product_id = data.get('product_id', '')
    quantity = data.get('quantity', 1)

    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        return jsonify({'error': 'Quantity must be a whole number'}), 400

    if quantity < 1:
        return jsonify({'error': 'Quantity must be at least 1'}), 400
    
    product = data_store.products.search(product_id)
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    if username not in data_store.cart_history:
        data_store.cart_history[username] = []
    
    cart = data_store.cart_history[username]
    
    existing_item = next((item for item in cart if item['product_id'] == product_id), None)
    if existing_item:
        existing_item['quantity'] += quantity
    else:
        cart.append({
            'product_id': product_id,
            'name': product['name'],
            'price': product['price'],
            'quantity': quantity,
            'image': product.get('image')
        })
    
    return jsonify({'message': 'Added to cart', 'cart': cart})


@app.route('/api/cart/remove', methods=['POST'])
@login_required
def remove_from_cart():
    username = session.get('username')
    data = request.json or {}
    product_id = data.get('product_id', '')
    
    cart = data_store.cart_history.get(username, [])
    cart = [item for item in cart if item['product_id'] != product_id]
    data_store.cart_history[username] = cart
    
    return jsonify({'message': 'Removed from cart', 'cart': cart})


# ============== CHECKOUT APIs ==============

@app.route('/api/checkout', methods=['POST'])
@login_required
def checkout():
    username = session.get('username')
    
    cart = data_store.cart_history.get(username, [])
    if not cart:
        return jsonify({'error': 'Cart is empty'}), 400
    
    order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
    subtotal = sum(item['price'] * item['quantity'] for item in cart)
    
    # Apply VIP discount
    discount = data_store.vip_system.calculate_discount(username, subtotal)
    discount_amount = subtotal - discount
    
    # Calculate shipping
    shipping = 0 if discount > 200 else 9.99
    
    total = discount + shipping
    
    order_data = {
        'order_id': order_id,
        'username': username,
        'items': cart,
        'subtotal': subtotal,
        'discount': discount_amount,
        'shipping': shipping,
        'total': total,
        'status': 'processing',
        'delivery_status': 'pending',
        'vip_tier': data_store.vip_system.get_user_tier(username),
        'created_at': datetime.now().isoformat()
    }
    
    data_store.orders.insert(order_id, order_data)
    data_store.order_queue.add_order(order_id, 2)
    
    # Update trending and recommendations
    for item in cart:
        product = data_store.products.search(item['product_id'])
        if product:
            for _ in range(item['quantity']):
                data_store.trending.record_purchase(item['product_id'])
            data_store.recommendation_graph.record_purchase(username, item['product_id'])
    
    # Add loyalty points
    points_earned = int(total)
    data_store.vip_system.add_points(username, points_earned)
    
    # Process order
    processed_order = data_store.order_queue.process_next()
    
    # Add delivery to queue
    data_store.delivery_optimizer.add_delivery(order_id, 'city_center', 2)
    
    data_store.cart_history[username] = []
    
    return jsonify({
        'message': 'Order placed successfully',
        'order_id': order_id,
        'total': total,
        'points_earned': points_earned,
        'status': 'processing'
    })


@app.route('/api/orders', methods=['GET'])
@login_required
def get_orders():
    username = session.get('username')
    user_orders = []
    
    for order_id in data_store.orders.keys():
        order = data_store.orders.search(order_id)
        if order and order.get('username') == username:
            user_orders.append(order)
    
    user_orders.sort(key=lambda x: x.get('created_at', ''), reverse=True)
    return jsonify(user_orders)


# ============== DELIVERY APIs ==============

@app.route('/api/track/<order_id>')
@login_required
def track_delivery(order_id):
    order = data_store.orders.search(order_id)
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    
    # Simulate delivery progress
    delivery_updates = [
        {'status': 'Order Placed', 'timestamp': order['created_at'], 'completed': True},
        {'status': 'Payment Confirmed', 'timestamp': order['created_at'], 'completed': True},
        {'status': 'Processing', 'timestamp': datetime.now().isoformat(), 'completed': True},
        {'status': 'Shipped', 'timestamp': datetime.now().isoformat(), 'completed': True},
        {'status': 'Out for Delivery', 'timestamp': datetime.now().isoformat(), 'completed': False},
        {'status': 'Delivered', 'timestamp': '', 'completed': False},
    ]
    
    return jsonify({
        'order_id': order_id,
        'status': order.get('delivery_status', 'processing'),
        'timeline': delivery_updates,
        'estimated_delivery': (datetime.now() + timedelta(days=2)).isoformat()
    })


# ============== VIP APIs ==============

@app.route('/api/vip/benefits')
@login_required
def get_vip_benefits():
    username = session.get('username')
    tier = data_store.vip_system.get_user_tier(username)
    points = data_store.vip_system.get_points(username)
    benefits = data_store.vip_system.get_tier_benefits(username)
    
    # Calculate points to next tier
    next_tier_points = {'bronze': 1000, 'silver': 5000, 'gold': 10000, 'platinum': float('inf')}
    current_threshold = {'bronze': 0, 'silver': 1000, 'gold': 5000, 'platinum': 10000}
    
    points_to_next = next_tier_points.get(tier, 0) - points
    
    return jsonify({
        'tier': tier,
        'points': points,
        'benefits': benefits,
        'points_to_next_tier': max(0, points_to_next),
        'current_threshold': current_threshold.get(tier, 0)
    })


# ============== ADMIN APIs ==============

@app.route('/api/admin/stats')
@login_required
def get_admin_stats():
    if session.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    # Get top users
    top_users = data_store.user_rankings.get_top_users(10)
    
    # Get trending
    trending = data_store.trending.get_top_k(10)
    
    # Get order count
    order_count = len(data_store.orders)
    
    # Get pending deliveries
    pending_deliveries = data_store.delivery_optimizer.get_queue_size()
    
    return jsonify({
        'total_orders': order_count,
        'pending_deliveries': pending_deliveries,
        'top_users': [{'user_id': uid, 'purchases': score} for uid, score in top_users],
        'trending_products': trending[:5]
    })


if __name__ == '__main__':
    debug_mode = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
    port = int(os.getenv('PORT', '5000'))
    app.run(debug=debug_mode, host='0.0.0.0', port=port)
