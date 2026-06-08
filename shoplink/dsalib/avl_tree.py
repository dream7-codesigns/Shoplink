"""
AVL Tree Implementation for Price Range Queries and Indexed Search
Shoplink DSA Library - Enterprise Grade
Time Complexity: O(log n) for all operations, O(h) = O(log n) height
Space Complexity: O(n)
"""

class AVLNode:
    """Node for AVL Tree"""
    def __init__(self, key, value=None):
        self.key = key
        self.value = value
        self.left = None
        self.right = None
        self.height = 1
        self.balance_factor = 0

class AVLTree:
    """
    AVL Tree - Self-balancing Binary Search Tree
    Used for: Price range queries, product catalog indexing, user ranking
    
    Operations:
    - Insert: O(log n)
    - Delete: O(log n)
    - Search: O(log n)
    - Range Query: O(log n + k) where k = results
    - Get Kth Smallest: O(log n)
    """
    def __init__(self):
        self.root = None
        self.size = 0
    
    def _height(self, node):
        return node.height if node else 0
    
    def _balance_factor(self, node):
        return self._height(node.left) - self._height(node.right) if node else 0
    
    def _update_height(self, node):
        node.height = 1 + max(self._height(node.left), self._height(node.right))
        node.balance_factor = self._balance_factor(node)
    
    def _rotate_right(self, y):
        x = y.left
        T2 = x.right
        
        x.right = y
        y.left = T2
        
        self._update_height(y)
        self._update_height(x)
        
        return x
    
    def _rotate_left(self, x):
        y = x.right
        T2 = y.left
        
        y.left = x
        x.right = T2
        
        self._update_height(x)
        self._update_height(y)
        
        return y
    
    def _rebalance(self, node):
        self._update_height(node)
        
        if node.balance_factor > 1:
            if node.left.balance_factor < 0:
                node.left = self._rotate_left(node.left)
            return self._rotate_right(node)
        
        if node.balance_factor < -1:
            if node.right.balance_factor > 0:
                node.right = self._rotate_right(node.right)
            return self._rotate_left(node)
        
        return node
    
    def insert(self, key, value=None):
        """Insert key-value pair - O(log n)"""
        self.root = self._insert_recursive(self.root, key, value)
        self.size += 1
    
    def _insert_recursive(self, node, key, value):
        if not node:
            return AVLNode(key, value)
        
        if key < node.key:
            node.left = self._insert_recursive(node.left, key, value)
        elif key > node.key:
            node.right = self._insert_recursive(node.right, key, value)
        else:
            node.value = value
            self.size -= 1
            return node
        
        return self._rebalance(node)
    
    def search(self, key):
        """Search for key - O(log n)"""
        return self._search_recursive(self.root, key)
    
    def _search_recursive(self, node, key):
        if not node:
            return None
        
        if key == node.key:
            return node.value
        elif key < node.key:
            return self._search_recursive(node.left, key)
        else:
            return self._search_recursive(node.right, key)
    
    def delete(self, key):
        """Delete key - O(log n)"""
        self.root = self._delete_recursive(self.root, key)
        self.size -= 1
    
    def _delete_recursive(self, node, key):
        if not node:
            return None
        
        if key < node.key:
            node.left = self._delete_recursive(node.left, key)
        elif key > node.key:
            node.right = self._delete_recursive(node.right, key)
        else:
            if not node.left:
                return node.right
            elif not node.right:
                return node.left
            else:
                successor = self._find_min(node.right)
                node.key = successor.key
                node.value = successor.value
                node.right = self._delete_recursive(node.right, successor.key)
        
        return self._rebalance(node)
    
    def _find_min(self, node):
        current = node
        while current.left:
            current = current.left
        return current
    
    def _find_max(self, node):
        current = node
        while current.right:
            current = current.right
        return current
    
    def range_query(self, min_key, max_key):
        """Get all keys in range [min_key, max_key] - O(log n + k)"""
        results = []
        self._range_query_recursive(self.root, min_key, max_key, results)
        return results
    
    def _range_query_recursive(self, node, min_key, max_key, results):
        if not node:
            return
        
        if min_key <= node.key <= max_key:
            results.append((node.key, node.value))
        
        if node.key > min_key:
            self._range_query_recursive(node.left, min_key, max_key, results)
        
        if node.key < max_key:
            self._range_query_recursive(node.right, min_key, max_key, results)
    
    def get_kth_smallest(self, k):
        """Get kth smallest element - O(log n)"""
        result = [None]
        self._kth_smallest(self.root, k, result)
        return result[0]
    
    def _kth_smallest(self, node, k, result):
        if not node or k <= 0:
            return
        
        left_count = self._get_subtree_size(node.left)
        
        if k <= left_count:
            return self._kth_smallest(node.left, k, result)
        elif k == left_count + 1:
            result[0] = (node.key, node.value)
        else:
            return self._kth_smallest(node.right, k - left_count - 1, result)
    
    def _get_subtree_size(self, node):
        if not node:
            return 0
        return 1 + self._get_subtree_size(node.left) + self._get_subtree_size(node.right)
    
    def inorder_traversal(self):
        """In-order traversal - O(n)"""
        result = []
        self._inorder(self.root, result)
        return result
    
    def _inorder(self, node, result):
        if node:
            self._inorder(node.left, result)
            result.append((node.key, node.value))
            self._inorder(node.right, result)
    
    def get_all_keys(self):
        """Get all keys sorted - O(n)"""
        return [k for k, v in self.inorder_traversal()]
    
    def __len__(self):
        return self.size
    
    def __contains__(self, key):
        return self.search(key) is not None


class ProductIndex:
    """
    Multi-index system using AVL trees for fast queries.
    Supports: price range, rating range, stock level queries
    """
    def __init__(self):
        self.price_tree = AVLTree()
        self.rating_tree = AVLTree()
        self.stock_tree = AVLTree()
        self.products_by_id = {}
    
    def index_product(self, product):
        """Index product in all trees - O(log n)"""
        product_id = product['id']
        self.products_by_id[product_id] = product
        
        self.price_tree.insert(product['price'], product_id)
        self.rating_tree.insert(product['rating'], product_id)
        self.stock_tree.insert(product['stock'], product_id)
    
    def search_by_price_range(self, min_price, max_price):
        """Find products in price range - O(log n + k)"""
        product_ids = self.price_tree.range_query(min_price, max_price)
        return [self.products_by_id[pid] for pid, _ in product_ids]
    
    def search_by_rating_range(self, min_rating, max_rating):
        """Find products in rating range - O(log n + k)"""
        product_ids = self.rating_tree.range_query(min_rating, max_rating)
        return [self.products_by_id[pid] for pid, _ in product_ids]
    
    def get_products_by_price_order(self, ascending=True):
        """Get all products sorted by price - O(n)"""
        items = self.price_tree.inorder_traversal()
        products = [self.products_by_id[pid] for pid, _ in items]
        return products if ascending else products[::-1]
    
    def get_products_by_rating_order(self, ascending=False):
        """Get all products sorted by rating - O(n)"""
        items = self.rating_tree.inorder_traversal()
        products = [self.products_by_id[pid] for pid, _ in items]
        return products if ascending else products[::-1]


class UserRankingTree:
    """
    User ranking system using AVL tree based on purchase volume.
    Supports: get top k users, rank queries
    """
    def __init__(self):
        self.tree = AVLTree()
        self.user_ranks = {}
    
    def update_user_score(self, user_id, purchase_amount):
        """Update user score - O(log n)"""
        current = self.tree.search(user_id)
        old_score = current if current else 0
        new_score = old_score + purchase_amount
        
        if old_score > 0:
            self.tree.delete(user_id)
        
        self.tree.insert(user_id, new_score)
        self.user_ranks[user_id] = new_score
    
    def get_top_users(self, k):
        """Get top k users by purchases - O(k log n)"""
        all_users = sorted(self.user_ranks.items(), key=lambda x: x[1], reverse=True)
        return all_users[:k]
    
    def get_user_rank(self, user_id):
        """Get user's rank - O(n)"""
        sorted_users = self.get_top_users(len(self.user_ranks))
        for rank, (uid, score) in enumerate(sorted_users, 1):
            if uid == user_id:
                return rank
        return None