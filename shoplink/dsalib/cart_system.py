"""
Multi-Cart and Wishlist System with Stack-based Undo
Shoplink DSA Library
"""

from .stack import Stack

class CartItem:
    """Individual cart item with variant support"""
    def __init__(self, product_id, name, price, quantity, variant=None):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.quantity = quantity
        self.variant = variant or {}
        self.added_at = None
    
    def to_dict(self):
        return {
            'product_id': self.product_id,
            'name': self.name,
            'price': self.price,
            'quantity': self.quantity,
            'variant': self.variant
        }


class ShoppingCart:
    """
    Shopping cart with undo capability using stack.
    """
    def __init__(self, name="default"):
        self.name = name
        self.items = []
        self.undo_stack = Stack()
    
    def add_item(self, product_id, name, price, quantity=1, variant=None):
        """Add item to cart with undo support - O(1)"""
        # Check if item exists with same variant
        for item in self.items:
            if item.product_id == product_id and item.variant == (variant or {}):
                old_qty = item.quantity
                item.quantity += quantity
                
                # Record for undo
                self.undo_stack.push({
                    'action': 'add',
                    'product_id': product_id,
                    'old_quantity': old_qty,
                    'new_quantity': item.quantity,
                    'variant': variant
                })
                return True
        
        # Add new item
        new_item = CartItem(product_id, name, price, quantity, variant)
        self.items.append(new_item)
        
        # Record for undo
        self.undo_stack.push({
            'action': 'add',
            'product_id': product_id,
            'quantity': quantity,
            'variant': variant
        })
        return True
    
    def remove_item(self, product_id, variant=None):
        """Remove item from cart - O(n)"""
        for i, item in enumerate(self.items):
            if item.product_id == product_id and item.variant == (variant or {}):
                removed = self.items.pop(i)
                
                # Record for undo
                self.undo_stack.push({
                    'action': 'remove',
                    'product_id': product_id,
                    'item_data': removed.to_dict(),
                    'variant': variant
                })
                return True
        return False
    
    def update_quantity(self, product_id, quantity, variant=None):
        """Update item quantity - O(n)"""
        for item in self.items:
            if item.product_id == product_id and item.variant == (variant or {}):
                old_qty = item.quantity
                
                if quantity <= 0:
                    return self.remove_item(product_id, variant)
                
                item.quantity = quantity
                
                # Record for undo
                self.undo_stack.push({
                    'action': 'update',
                    'product_id': product_id,
                    'old_quantity': old_qty,
                    'new_quantity': quantity,
                    'variant': variant
                })
                return True
        return False
    
    def undo(self):
        """Undo last action - O(1)"""
        if self.undo_stack.is_empty():
            return None
        
        action = self.undo_stack.pop()
        
        if action['action'] == 'add':
            # Undo add = remove
            product_id = action['product_id']
            variant = action.get('variant')
            
            if action.get('new_quantity', 1) != action.get('old_quantity', 0):
                # Just reduce quantity
                for item in self.items:
                    if item.product_id == product_id:
                        item.quantity = action.get('old_quantity', 1)
            else:
                # Remove completely
                self.items = [i for i in self.items if i.product_id != product_id]
        
        elif action['action'] == 'remove':
            # Undo remove = add back
            item_data = action['item_data']
            self.items.append(CartItem(
                item_data['product_id'],
                item_data['name'],
                item_data['price'],
                item_data['quantity'],
                item_data.get('variant')
            ))
        
        elif action['action'] == 'update':
            # Undo update = restore old quantity
            for item in self.items:
                if item.product_id == action['product_id']:
                    item.quantity = action['old_quantity']
        
        return action
    
    def can_undo(self):
        """Check if undo is available - O(1)"""
        return not self.undo_stack.is_empty()
    
    def get_total(self):
        """Calculate cart total - O(n)"""
        return sum(item.price * item.quantity for item in self.items)
    
    def get_item_count(self):
        """Get total item count - O(1)"""
        return sum(item.quantity for item in self.items)
    
    def clear(self):
        """Clear cart - O(1)"""
        self.items = []
        self.undo_stack.clear()
    
    def to_list(self):
        """Convert to list - O(n)"""
        return [item.to_dict() for item in self.items]


class MultiCartManager:
    """
    Multi-cart system with save for later and compare.
    """
    def __init__(self):
        self.carts = {}
        self.saved_for_later = {}
        self.comparison_lists = {}
    
    def get_cart(self, user_id, cart_name="default"):
        """Get or create cart - O(1)"""
        key = f"{user_id}_{cart_name}"
        
        if key not in self.carts:
            self.carts[key] = ShoppingCart(cart_name)
        
        return self.carts[key]
    
    def save_for_later(self, user_id, product_id):
        """Save item for later - O(1)"""
        if user_id not in self.saved_for_later:
            self.saved_for_later[user_id] = []
        
        cart = self.get_cart(user_id)
        
        # Find item in cart
        for i, item in enumerate(cart.items):
            if item.product_id == product_id:
                self.saved_for_later[user_id].append(item.to_dict())
                cart.items.pop(i)
                return True
        
        return False
    
    def move_to_cart(self, user_id, product_id):
        """Move item from saved to cart - O(n)"""
        if user_id not in self.saved_for_later:
            return False
        
        for i, item in enumerate(self.saved_for_later[user_id]):
            if item['product_id'] == product_id:
                cart = self.get_cart(user_id)
                cart.add_item(
                    item['product_id'],
                    item['name'],
                    item['price'],
                    item['quantity'],
                    item.get('variant')
                )
                self.saved_for_later[user_id].pop(i)
                return True
        
        return False
    
    def get_saved_items(self, user_id):
        """Get saved for later items - O(1)"""
        return self.saved_for_later.get(user_id, [])
    
    def create_comparison(self, user_id, name="default"):
        """Create comparison list - O(1)"""
        key = f"{user_id}_{name}"
        
        if key not in self.comparison_lists:
            self.comparison_lists[key] = []
        
        return self.comparison_lists[key]
    
    def add_to_comparison(self, user_id, product_id, max_items=4):
        """Add product to comparison - O(1)"""
        comp = self.create_comparison(user_id)
        
        if len(comp) >= max_items:
            return False, "Comparison list full"
        
        if product_id not in comp:
            comp.append(product_id)
        
        return True, comp
    
    def remove_from_comparison(self, user_id, product_id):
        """Remove product from comparison - O(n)"""
        key = f"{user_id}_default"
        
        if key in self.comparison_lists:
            try:
                self.comparison_lists[key].remove(product_id)
                return True
            except ValueError:
                pass
        
        return False


class WishlistWithAlerts:
    """
    Wishlist with price drop alerts using heap monitoring.
    """
    def __init__(self):
        self.wishlists = {}
        self.price_alerts = {}
        self.alert_heap = []
    
    def add_to_wishlist(self, user_id, product_id, product_info):
        """Add to wishlist - O(1)"""
        if user_id not in self.wishlists:
            self.wishlists[user_id] = []
        
        if product_id not in [p['product_id'] for p in self.wishlists[user_id]]:
            self.wishlists[user_id].append({
                'product_id': product_id,
                'name': product_info.get('name'),
                'price': product_info.get('price'),
                'added_at': None,
                'target_price': product_info.get('target_price')
            })
    
    def remove_from_wishlist(self, user_id, product_id):
        """Remove from wishlist - O(n)"""
        if user_id in self.wishlists:
            self.wishlists[user_id] = [
                p for p in self.wishlists[user_id] 
                if p['product_id'] != product_id
            ]
    
    def get_wishlist(self, user_id):
        """Get user wishlist - O(1)"""
        return self.wishlists.get(user_id, [])
    
    def set_price_alert(self, user_id, product_id, target_price):
        """Set price alert - O(log n)"""
        key = f"{user_id}_{product_id}"
        self.price_alerts[key] = target_price
        
        # Add to priority queue (lower target price = higher priority)
        import heapq
        heapq.heappush(self.alert_heap, (target_price, user_id, product_id))
    
    def check_price_drops(self, product_id, current_price):
        """Check for price drops - O(n)"""
        affected = []
        
        for user_id, items in self.wishlists.items():
            for item in items:
                if item['product_id'] == product_id:
                    target = item.get('target_price')
                    if target and current_price <= target:
                        affected.append({
                            'user_id': user_id,
                            'product_id': product_id,
                            'target_price': target,
                            'current_price': current_price,
                            'drop_amount': target - current_price
                        })
        
        return affected
    
    def get_all_alerts(self):
        """Get all pending alerts - O(n)"""
        return list(self.price_alerts.items())


class PromoCodeSystem:
    """
    Promo code validation with hash table lookup.
    """
    def __init__(self):
        self.codes = {}
        self.usage_limits = {}
        self.used_codes = {}
    
    def add_promo_code(self, code, discount_percent, min_purchase=0, max_uses=None):
        """Add promo code - O(1)"""
        self.codes[code.upper()] = {
            'discount': discount_percent,
            'min_purchase': min_purchase,
            'max_uses': max_uses,
            'uses': 0
        }
    
    def validate_code(self, code, user_id, cart_total):
        """Validate promo code - O(1)"""
        code_upper = code.upper()
        
        if code_upper not in self.codes:
            return {'valid': False, 'error': 'Invalid promo code'}
        
        promo = self.codes[code_upper]
        
        if cart_total < promo['min_purchase']:
            return {'valid': False, 'error': f'Minimum purchase ${promo["min_purchase"]} required'}
        
        if promo['max_uses'] and promo['uses'] >= promo['max_uses']:
            return {'valid': False, 'error': 'Promo code usage limit reached'}
        
        user_key = f"{user_id}_{code_upper}"
        if user_key in self.used_codes:
            return {'valid': False, 'error': 'Promo code already used'}
        
        return {
            'valid': True,
            'discount': promo['discount'],
            'code': code_upper
        }
    
    def apply_code(self, code, user_id, cart_total):
        """Apply promo code and calculate discount"""
        validation = self.validate_code(code, user_id, cart_total)
        
        if not validation['valid']:
            return validation
        
        discount_amount = cart_total * (validation['discount'] / 100)
        final_total = cart_total - discount_amount
        
        # Record usage
        code_upper = code.upper()
        self.codes[code_upper]['uses'] += 1
        
        user_key = f"{user_id}_{code_upper}"
        self.used_codes[user_key] = True
        
        return {
            'valid': True,
            'original_total': cart_total,
            'discount_amount': discount_amount,
            'final_total': final_total,
            'discount_percent': validation['discount']
        }