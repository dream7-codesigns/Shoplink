"""
Flash Sale System with Priority Queue
Shoplink DSA Library - Enterprise Grade
Handles high concurrency flash sales with priority tiers
"""

from heapq import heappush, heappop

class FlashSaleItem:
    """Flash sale product with time and quantity constraints"""
    def __init__(self, product_id, original_price, sale_price, quantity, start_time, end_time):
        self.product_id = product_id
        self.original_price = original_price
        self.sale_price = sale_price
        self.quantity = quantity
        self.sold = 0
        self.start_time = start_time
        self.end_time = end_time
        self.status = 'upcoming'
    
    def discount_percent(self):
        return int((1 - self.sale_price / self.original_price) * 100)
    
    def is_active(self, current_time):
        return self.start_time <= current_time <= self.end_time
    
    def is_sold_out(self):
        return self.sold >= self.quantity


class FlashSaleQueue:
    """
    Priority queue for flash sale order processing.
    VIP customers get priority processing.
    """
    def __init__(self):
        self.queue = []
        self.processed = set()
    
    def add_request(self, user_id, product_id, quantity, vip_tier):
        """
        Add flash sale request with priority.
        Priority: Platinum(1) > Gold(2) > Silver(3) > Bronze(4) > Regular(5)
        """
        priority_map = {'platinum': 1, 'gold': 2, 'silver': 3, 'bronze': 4, 'regular': 5}
        priority = priority_map.get(vip_tier, 5)
        
        heappush(self.queue, (priority, user_id, product_id, quantity))
    
    def process_next(self):
        """Process next request - O(log n)"""
        if not self.queue:
            return None
        
        priority, user_id, product_id, quantity = heappop(self.queue)
        return {
            'priority': priority,
            'user_id': user_id,
            'product_id': product_id,
            'quantity': quantity
        }
    
    def get_pending_count(self):
        return len(self.queue)
    
    def is_empty(self):
        return len(self.queue) == 0


class FlashSaleManager:
    """
    Manages flash sales with time-based status updates.
    Uses heap for priority processing.
    """
    def __init__(self):
        self.active_sales = {}
        self.upcoming_sales = {}
        self.user_purchase_limits = {}
        self.sale_queue = FlashSaleQueue()
    
    def create_flash_sale(self, product_id, original_price, sale_price, quantity, start_time, end_time):
        """Create new flash sale - O(1)"""
        sale = FlashSaleItem(product_id, original_price, sale_price, quantity, start_time, end_time)
        self.upcoming_sales[product_id] = sale
        return sale
    
    def activate_sale(self, product_id, current_time):
        """Move sale to active - O(1)"""
        if product_id in self.upcoming_sales:
            sale = self.upcoming_sales.pop(product_id)
            sale.status = 'active'
            self.active_sales[product_id] = sale
            return sale
        return None
    
    def end_sale(self, product_id):
        """End flash sale - O(1)"""
        if product_id in self.active_sales:
            sale = self.active_sales.pop(product_id)
            sale.status = 'ended'
            return sale
        return None
    
    def get_active_sales(self):
        """Get all active sales - O(n)"""
        return list(self.active_sales.values())
    
    def get_upcoming_sales(self):
        """Get all upcoming sales - O(n)"""
        return list(self.upcoming_sales.values())
    
    def process_purchase(self, user_id, product_id, quantity, vip_tier='regular'):
        """Process flash sale purchase - O(log n)"""
        if product_id not in self.active_sales:
            return {'success': False, 'error': 'Flash sale not active'}
        
        sale = self.active_sales[product_id]
        
        if sale.is_sold_out():
            return {'success': False, 'error': 'Sold out'}
        
        limit = self.user_purchase_limits.get(product_id, 1)
        if self._get_user_purchases(user_id, product_id) >= limit:
            return {'success': False, 'error': 'Purchase limit reached'}
        
        if sale.quantity - sale.sold < quantity:
            return {'success': False, 'error': 'Insufficient stock'}
        
        self.sale_queue.add_request(user_id, product_id, quantity, vip_tier)
        
        result = self.sale_queue.process_next()
        
        if result:
            sale.sold += quantity
            return {'success': True, 'order_id': f'FS-{product_id}-{user_id}'}
        
        return {'success': False, 'error': 'Processing failed'}
    
    def _get_user_purchases(self, user_id, product_id):
        return 0


class VIPTierSystem:
    """
    VIP Tier System with priority benefits.
    Tiers: Bronze, Silver, Gold, Platinum
    Benefits managed via priority queue.
    """
    TIERS = {
        'bronze': {'discount': 0, 'free_shipping': False, 'priority_support': False, 'max_cart': 50},
        'silver': {'discount': 2, 'free_shipping': False, 'priority_support': False, 'max_cart': 100},
        'gold': {'discount': 5, 'free_shipping': True, 'priority_support': False, 'max_cart': 200},
        'platinum': {'discount': 10, 'free_shipping': True, 'priority_support': True, 'max_cart': 500}
    }
    
    def __init__(self):
        self.user_tiers = {}
        self.user_points = {}
        self.points_queue = []
    
    def set_user_tier(self, user_id, tier):
        """Set user VIP tier - O(1)"""
        if tier in self.TIERS:
            self.user_tiers[user_id] = tier
    
    def get_user_tier(self, user_id):
        """Get user tier - O(1)"""
        return self.user_tiers.get(user_id, 'bronze')
    
    def get_tier_benefits(self, user_id):
        """Get benefits for user - O(1)"""
        tier = self.get_user_tier(user_id)
        return self.TIERS.get(tier, self.TIERS['bronze'])
    
    def add_points(self, user_id, points):
        """Add loyalty points - O(log n)"""
        current = self.user_points.get(user_id, 0)
        self.user_points[user_id] = current + points
        
        tier = self._calculate_tier(self.user_points[user_id])
        self.user_tiers[user_id] = tier
        
        heappush(self.points_queue, (-self.user_points[user_id], user_id))
    
    def _calculate_tier(self, points):
        """Calculate tier based on points - O(1)"""
        if points >= 10000:
            return 'platinum'
        elif points >= 5000:
            return 'gold'
        elif points >= 1000:
            return 'silver'
        else:
            return 'bronze'
    
    def get_points(self, user_id):
        """Get user points - O(1)"""
        return self.user_points.get(user_id, 0)
    
    def get_top_members(self, k=10):
        """Get top k members by points - O(k log n)"""
        sorted_users = sorted(self.user_points.items(), key=lambda x: x[1], reverse=True)
        return sorted_users[:k]
    
    def calculate_discount(self, user_id, amount):
        """Calculate discounted price - O(1)"""
        benefits = self.get_tier_benefits(user_id)
        discount = benefits['discount']
        return amount * (1 - discount / 100)


class DeliveryRouteOptimizer:
    """
    Delivery route optimization using priority queue.
    Similar to Dijkstra's algorithm for finding optimal delivery paths.
    """
    def __init__(self):
        self.delivery_graph = {}
        self.pending_deliveries = []
        self._queue_size = 0
    
    def add_location(self, location, coordinates):
        """Add delivery location - O(1)"""
        self.delivery_graph[location] = {
            'coordinates': coordinates,
            'neighbors': {}
        }
    
    def add_route(self, from_loc, to_loc, distance):
        """Add delivery route - O(1)"""
        if from_loc in self.delivery_graph and to_loc in self.delivery_graph:
            self.delivery_graph[from_loc]['neighbors'][to_loc] = distance
            self.delivery_graph[to_loc]['neighbors'][from_loc] = distance
    
    def add_delivery(self, order_id, destination, priority):
        """Add delivery to queue - O(log n)"""
        heappush(self.pending_deliveries, (priority, order_id, destination))
        self._queue_size += 1
    
    def get_next_delivery(self):
        """Get next delivery by priority - O(log n)"""
        if not self.pending_deliveries:
            return None
        result = heappop(self.pending_deliveries)
        self._queue_size = max(0, self._queue_size - 1)
        return result
    
    def get_queue_size(self):
        return self._queue_size
    
    def find_shortest_path(self, start, end):
        """Find shortest path using Dijkstra - O((V+E) log V)"""
        distances = {start: 0}
        previous = {}
        pq = [(0, start)]
        visited = set()
        
        while pq:
            current_dist, current = heappop(pq)
            
            if current in visited:
                continue
            visited.add(current)
            
            if current == end:
                break
            
            for neighbor, weight in self.delivery_graph[current]['neighbors'].items():
                if neighbor not in visited:
                    new_dist = current_dist + weight
                    if new_dist < distances.get(neighbor, float('inf')):
                        distances[neighbor] = new_dist
                        previous[neighbor] = current
                        heappush(pq, (new_dist, neighbor))
        
        if end not in distances:
            return None
        
        path = []
        current = end
        while current:
            path.append(current)
            current = previous.get(current)
        
        return path[::-1], distances[end]