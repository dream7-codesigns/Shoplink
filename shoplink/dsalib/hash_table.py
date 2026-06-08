"""
Hash Table Implementation with Chaining for Collision Handling
Shoplink DSA Library - Chapter 23 System Design
Time Complexity Analysis:
- Average case: O(1) for insert, search, delete
- Worst case: O(n) when all keys hash to same bucket (degeneration)
- Space Complexity: O(n + m) where n = items, m = buckets
"""

class HashNode:
    """Node for chaining in hash table"""
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.next = None

class HashTable:
    """
    Hash Table using Chaining (Linked List) for collision handling.
    Uses polynomial rolling hash for string keys.
    """
    def __init__(self, initial_capacity=16, load_factor_threshold=0.75):
        self.capacity = initial_capacity
        self.size = 0
        self.load_factor_threshold = load_factor_threshold
        self.buckets = [None] * self.capacity
    
    def _hash(self, key):
        """Polynomial rolling hash for string keys - O(k) where k = key length"""
        if isinstance(key, int):
            return key % self.capacity
        
        hash_value = 0
        prime = 31
        for char in str(key):
            hash_value = (hash_value * prime + ord(char)) % self.capacity
        return hash_value
    
    def _resize(self):
        """Double capacity and rehash all elements - O(n)"""
        old_buckets = self.buckets
        self.capacity *= 2
        self.buckets = [None] * self.capacity
        self.size = 0
        
        for bucket in old_buckets:
            current = bucket
            while current:
                self.insert(current.key, current.value)
                current = current.next
    
    def insert(self, key, value):
        """Insert or update key-value pair - O(1) average, O(n) worst"""
        if self.size / self.capacity >= self.load_factor_threshold:
            self._resize()
        
        index = self._hash(key)
        current = self.buckets[index]
        
        while current:
            if current.key == key:
                current.value = value
                return
            current = current.next
        
        new_node = HashNode(key, value)
        new_node.next = self.buckets[index]
        self.buckets[index] = new_node
        self.size += 1
    
    def search(self, key):
        """Search for key - O(1) average, O(n) worst"""
        index = self._hash(key)
        current = self.buckets[index]
        
        while current:
            if current.key == key:
                return current.value
            current = current.next
        return None
    
    def delete(self, key):
        """Delete key-value pair - O(1) average, O(n) worst"""
        index = self._hash(key)
        current = self.buckets[index]
        prev = None
        
        while current:
            if current.key == key:
                if prev:
                    prev.next = current.next
                else:
                    self.buckets[index] = current.next
                self.size -= 1
                return True
            prev = current
            current = current.next
        return False
    
    def get_all_items(self):
        """Return all key-value pairs - O(n)"""
        items = []
        for bucket in self.buckets:
            current = bucket
            while current:
                items.append((current.key, current.value))
                current = current.next
        return items
    
    def keys(self):
        """Return all keys - O(n)"""
        return [k for k, v in self.get_all_items()]
    
    def values(self):
        """Return all values - O(n)"""
        return [v for k, v in self.get_all_items()]
    
    def __len__(self):
        return self.size
    
    def __contains__(self, key):
        return self.search(key) is not None