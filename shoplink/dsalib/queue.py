"""
Queue Implementation for Order Processing Pipeline
Shoplink DSA Library
Time Complexity: O(1) for enqueue, dequeue, peek - O(n) for space
"""

class Queue:
    """
    Queue data structure using circular buffer for efficiency.
    Used for: order processing, payment queue, inventory alerts.
    """
    def __init__(self, capacity=None):
        self.capacity = capacity
        self._data = [None] * (capacity if capacity else 16)
        self.front = 0
        self.rear = -1
        self.size = 0
    
    def enqueue(self, item):
        """Add item to queue - O(1) amortized"""
        if self.is_full():
            if self.capacity is None:
                self._resize()
            else:
                raise IndexError("Queue is full")
        
        self.rear = (self.rear + 1) % len(self._data)
        self._data[self.rear] = item
        self.size += 1
    
    def dequeue(self):
        """Remove and return front item - O(1)"""
        if self.is_empty():
            raise IndexError("Dequeue from empty queue")
        
        item = self._data[self.front]
        self.front = (self.front + 1) % len(self._data)
        self.size -= 1
        return item
    
    def peek(self):
        """View front item - O(1)"""
        if self.is_empty():
            return None
        return self._data[self.front]
    
    def is_empty(self):
        """Check if queue is empty - O(1)"""
        return self.size == 0
    
    def is_full(self):
        """Check if queue is full - O(1)"""
        return self.size == len(self._data)
    
    def _resize(self):
        """Double queue capacity - O(n)"""
        new_data = [None] * (len(self._data) * 2)
        for i in range(self.size):
            new_data[i] = self._data[(self.front + i) % len(self._data)]
        self._data = new_data
        self.front = 0
        self.rear = self.size - 1
    
    def to_list(self):
        """Convert queue to list - O(n)"""
        result = []
        for i in range(self.size):
            result.append(self._data[(self.front + i) % len(self._data)])
        return result


class PriorityQueue:
    """
    Priority Queue using min-heap for order processing.
    Lower priority value = higher priority (processed first).
    Time Complexity: O(log n) for enqueue/dequeue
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
        """Maintain heap property after insert - O(log n)"""
        while i > 0 and self._heap[self._parent(i)][0] > self._heap[i][0]:
            self._swap(i, self._parent(i))
            i = self._parent(i)
    
    def _sift_down(self, i):
        """Maintain heap property after removal - O(log n)"""
        smallest = i
        left = self._left(i)
        right = self._right(i)
        
        if left < len(self._heap) and self._heap[left][0] < self._heap[smallest][0]:
            smallest = left
        if right < len(self._heap) and self._heap[right][0] < self._heap[smallest][0]:
            smallest = right
        
        if smallest != i:
            self._swap(i, smallest)
            self._sift_down(smallest)
    
    def enqueue(self, priority, item):
        """Add item with priority - O(log n)"""
        self._heap.append((priority, item))
        self._sift_up(len(self._heap) - 1)
    
    def dequeue(self):
        """Remove and return highest priority item - O(log n)"""
        if self.is_empty():
            raise IndexError("Priority queue is empty")
        
        item = self._heap[0]
        last = self._heap.pop()
        
        if self._heap:
            self._heap[0] = last
            self._sift_down(0)
        
        return item[1]
    
    def peek(self):
        """View highest priority item - O(1)"""
        return self._heap[0][1] if self._heap else None
    
    def is_empty(self):
        """Check if empty - O(1)"""
        return len(self._heap) == 0
    
    def size(self):
        """Return size - O(1)"""
        return len(self._heap)


class OrderProcessingQueue:
    """
    Order processing pipeline with priority levels.
    High priority: express shipping, VIP customers
    Normal priority: standard orders
    Low priority: backordered items
    """
    PRIORITY_EXPRESS = 1
    PRIORITY_NORMAL = 2
    PRIORITY_BACKORDER = 3
    
    def __init__(self):
        self.queue = PriorityQueue()
        self.processed = []
    
    def add_order(self, order_id, priority=None):
        """Add order to processing queue - O(log n)"""
        if priority is None:
            priority = self.PRIORITY_NORMAL
        self.queue.enqueue(priority, {
            'order_id': order_id,
            'timestamp': self._get_timestamp()
        })
    
    def process_next(self):
        """Process next order in queue - O(log n)"""
        if self.queue.is_empty():
            return None
        
        order = self.queue.dequeue()
        self.processed.append(order)
        return order
    
    def get_pending_count(self):
        """Get count of pending orders - O(1)"""
        return self.queue.size()
    
    def _get_timestamp(self):
        import time
        return time.time()