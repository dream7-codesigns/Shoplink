"""
Stack Implementation for Undo/History/Backtracking
Shoplink DSA Library
Time Complexity: O(1) for push, pop, peek - O(n) for space
"""

class Stack:
    """
    Stack data structure using dynamic array.
    Used for: undo actions, browse history, backtracking.
    """
    def __init__(self):
        self._data = []
    
    def push(self, item):
        """Push item onto stack - O(1) amortized"""
        self._data.append(item)
    
    def pop(self):
        """Pop item from stack - O(1)"""
        if self.is_empty():
            raise IndexError("Pop from empty stack")
        return self._data.pop()
    
    def peek(self):
        """View top item without removing - O(1)"""
        if self.is_empty():
            return None
        return self._data[-1]
    
    def is_empty(self):
        """Check if stack is empty - O(1)"""
        return len(self._data) == 0
    
    def size(self):
        """Return stack size - O(1)"""
        return len(self._data)
    
    def clear(self):
        """Clear all items - O(n)"""
        self._data = []
    
    def to_list(self):
        """Convert stack to list (top to bottom) - O(n)"""
        return self._data.copy()


class ActionHistory:
    """
    Action history for undo functionality in shopping cart.
    Supports: add item, remove item, clear cart.
    """
    def __init__(self):
        self.stack = Stack()
    
    def record_action(self, action_type, data):
        """Record an action for potential undo - O(1)"""
        self.stack.push({
            'type': action_type,
            'data': data,
            'timestamp': self._get_timestamp()
        })
    
    def undo(self):
        """Undo last action - O(1)"""
        if self.stack.is_empty():
            return None
        
        action = self.stack.pop()
        
        if action['type'] == 'add':
            return {'operation': 'remove', 'item': action['data']}
        elif action['type'] == 'remove':
            return {'operation': 'add', 'item': action['data']}
        elif action['type'] == 'clear':
            return {'operation': 'restore', 'items': action['data']}
        
        return None
    
    def _get_timestamp(self):
        """Get current timestamp - O(1)"""
        import time
        return time.time()
    
    def can_undo(self):
        """Check if undo is available - O(1)"""
        return not self.stack.is_empty()
    
    def clear_history(self):
        """Clear action history - O(n)"""
        self.stack.clear()


class BrowseHistory:
    """
    Browse history for backtracking through viewed products.
    Max size limited to prevent memory bloat.
    """
    def __init__(self, max_size=100):
        self.stack = Stack()
        self.max_size = max_size
    
    def push_page(self, page_info):
        """Add page to history - O(1)"""
        if self.stack.size() >= self.max_size:
            temp = self.stack.to_list()
            temp.pop(0)
            self.stack.clear()
            for item in temp:
                self.stack.push(item)
        self.stack.push(page_info)
    
    def go_back(self):
        """Go back to previous page - O(1)"""
        if self.stack.size() > 1:
            self.stack.pop()
            return self.stack.peek()
        return None
    
    def get_recent(self, n=10):
        """Get n most recent pages - O(n)"""
        pages = self.stack.to_list()
        return pages[-n:] if len(pages) >= n else pages
    
    def clear(self):
        """Clear browse history - O(n)"""
        self.stack.clear()