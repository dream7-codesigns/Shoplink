"""
Heap (Priority Queue) Implementation for Top-K Trending Products
Shoplink DSA Library
Time Complexity: O(log n) for insert/extract, O(1) for peek
Space Complexity: O(n)
"""

class MaxHeap:
    """
    Max Heap implementation for trending products ranking.
    Used for: top-k products by views/purchases, flash sale priority.
    """
    def __init__(self):
        self._heap = []
    
    def _parent(self, i):
        return (i - 1) // 2
    
    def _left(self, i):
        return 2 * i + 1
    
    def _right(self, i):
        return 2 * i + 2
    
    def _swap(self, i, j):
        self._heap[i], self._heap[j] = self._heap[j], self._heap[i]
    
    def _sift_up(self, i):
        """Maintain max heap property after insert - O(log n)"""
        while i > 0 and self._heap[self._parent(i)][1] < self._heap[i][1]:
            self._swap(i, self._parent(i))
            i = self._parent(i)
    
    def _sift_down(self, i):
        """Maintain max heap property after removal - O(log n)"""
        while True:
            largest = i
            left = self._left(i)
            right = self._right(i)
            
            if left < len(self._heap) and self._heap[left][1] > self._heap[largest][1]:
                largest = left
            if right < len(self._heap) and self._heap[right][1] > self._heap[largest][1]:
                largest = right
            
            if largest != i:
                self._swap(i, largest)
                i = largest
            else:
                break
    
    def insert(self, key, value):
        """Insert item with priority value - O(log n)"""
        self._heap.append((key, value))
        self._sift_up(len(self._heap) - 1)
    
    def extract_max(self):
        """Remove and return max item - O(log n)"""
        if self.is_empty():
            raise IndexError("Heap is empty")
        
        max_item = self._heap[0]
        last = self._heap.pop()
        
        if self._heap:
            self._heap[0] = last
            self._sift_down(0)
        
        return max_item
    
    def peek_max(self):
        """View max item without removal - O(1)"""
        return self._heap[0] if self._heap else None
    
    def is_empty(self):
        """Check if heap is empty - O(1)"""
        return len(self._heap) == 0
    
    def size(self):
        """Return heap size - O(1)"""
        return len(self._heap)
    
    def update_priority(self, key, new_value):
        """Update priority for existing key - O(n) worst, O(log n) avg"""
        for i, (k, v) in enumerate(self._heap):
            if k == key:
                old_value = v
                self._heap[i] = (key, new_value)
                if new_value > old_value:
                    self._sift_up(i)
                else:
                    self._sift_down(i)
                return True
        return False
    
    def get_all(self):
        """Return all items sorted by priority - O(n log n)"""
        sorted_items = sorted(self._heap, key=lambda x: x[1], reverse=True)
        return sorted_items


class TrendingProducts:
    """
    Trending products ranking using Max Heap.
    Maintains top-k products by views/purchases.
    Time Complexity: O(n log k) for getting top-k
    """
    def __init__(self, k=10):
        self.heap = MaxHeap()
        self.k = k
    
    def record_view(self, product_id):
        """Record product view - O(log n)"""
        existing = self._get_product_priority(product_id)
        if existing is not None:
            self.heap.update_priority(product_id, existing + 1)
        else:
            self.heap.insert(product_id, 1)
    
    def record_purchase(self, product_id):
        """Record purchase (worth 10 views) - O(log n)"""
        existing = self._get_product_priority(product_id)
        if existing is not None:
            self.heap.update_priority(product_id, existing + 10)
        else:
            self.heap.insert(product_id, 10)
    
    def _get_product_priority(self, product_id):
        """Get current priority for product - O(n)"""
        for key, value in self.heap._heap:
            if key == product_id:
                return value
        return None
    
    def get_top_k(self, k=None):
        """Get top k trending products - O(k log n)"""
        if k is None:
            k = self.k
        
        temp_heap = MaxHeap()
        for item in self.heap._heap:
            temp_heap.insert(item[0], item[1])
        
        result = []
        for _ in range(min(k, temp_heap.size())):
            if not temp_heap.is_empty():
                result.append(temp_heap.extract_max())
        
        return result
    
    def get_trending(self):
        """Get current trending products - O(k log n)"""
        return self.get_top_k()


class PriceSortHeap:
    """
    Heap-based price sorting for product catalog.
    Supports min-price and max-price sorting.
    """
    def __init__(self, ascending=True):
        self.ascending = ascending
        self._heap = []
    
    def _parent(self, i):
        return (i - 1) // 2
    
    def _left(self, i):
        return 2 * i + 1
    
    def _right(self, i):
        return 2 * i + 2
    
    def _swap(self, i, j):
        self._heap[i], self._heap[j] = self._heap[j], self._heap[i]
    
    def _sift_up(self, i):
        while i > 0:
            compare = self._heap[self._parent(i)][1] > self._heap[i][1] if self.ascending else self._heap[self._parent(i)][1] < self._heap[i][1]
            if compare:
                self._swap(i, self._parent(i))
                i = self._parent(i)
            else:
                break
    
    def _sift_down(self, i):
        while True:
            smallest = i
            left = self._left(i)
            right = self._right(i)
            
            if left < len(self._heap):
                compare = self._heap[left][1] < self._heap[smallest][1] if self.ascending else self._heap[left][1] > self._heap[smallest][1]
                if compare:
                    smallest = left
            if right < len(self._heap):
                compare = self._heap[right][1] < self._heap[smallest][1] if self.ascending else self._heap[right][1] > self._heap[smallest][1]
                if compare:
                    smallest = right
            
            if smallest != i:
                self._swap(i, smallest)
                i = smallest
            else:
                break
    
    def insert(self, product_id, price):
        """Insert product with price - O(log n)"""
        self._heap.append((product_id, price))
        self._sift_up(len(self._heap) - 1)
    
    def extract_sorted(self):
        """Extract products in sorted order - O(n log n)"""
        result = []
        while self._heap:
            result.append(self._heap[0])
            last = self._heap.pop()
            if self._heap:
                self._heap[0] = last
                self._sift_down(0)
        return result
    
    def is_empty(self):
        return len(self._heap) == 0
    
    def size(self):
        return len(self._heap)


class MinHeap:
    """Min heap for ascending price sort"""
    def __init__(self):
        self._heap = []
    
    def _parent(self, i):
        return (i - 1) // 2
    
    def _left(self, i):
        return 2 * i + 1
    
    def _right(self, i):
        return 2 * i + 2
    
    def _swap(self, i, j):
        self._heap[i], self._heap[j] = self._heap[j], self._heap[i]
    
    def _sift_up(self, i):
        while i > 0 and self._heap[self._parent(i)][1] > self._heap[i][1]:
            self._swap(i, self._parent(i))
            i = self._parent(i)
    
    def _sift_down(self, i):
        while True:
            smallest = i
            left = self._left(i)
            right = self._right(i)
            
            if left < len(self._heap) and self._heap[left][1] < self._heap[smallest][1]:
                smallest = left
            if right < len(self._heap) and self._heap[right][1] < self._heap[smallest][1]:
                smallest = right
            
            if smallest != i:
                self._swap(i, smallest)
                i = smallest
            else:
                break
    
    def insert(self, key, value):
        self._heap.append((key, value))
        self._sift_up(len(self._heap) - 1)
    
    def extract_min(self):
        if self.is_empty():
            raise IndexError("Heap is empty")
        
        min_item = self._heap[0]
        last = self._heap.pop()
        
        if self._heap:
            self._heap[0] = last
            self._sift_down(0)
        
        return min_item
    
    def peek(self):
        return self._heap[0] if self._heap else None
    
    def is_empty(self):
        return len(self._heap) == 0
    
    def size(self):
        return len(self._heap)