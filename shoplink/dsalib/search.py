"""
Searching Strategies: Trie for Autocomplete, Binary Search
Shoplink DSA Library
Time Complexity:
- Trie: O(m) for insert/search (m = word length), O(k) for prefix search
- Binary Search: O(log n)
"""

class TrieNode:
    """Node for Trie data structure"""
    def __init__(self):
        self.children = {}
        self.is_end = False
        self.product_ids = []


class Trie:
    """
    Trie (Prefix Tree) for product search autocomplete.
    Space Complexity: O(ALPHABET_SIZE * m * n) where m = avg length, n = words
    
    Use cases: search autocomplete, prefix matching, spell checking
    """
    def __init__(self):
        self.root = TrieNode()
        self.size = 0
    
    def insert(self, word, product_id=None):
        """
        Insert word into trie - O(m) where m = word length
        """
        node = self.root
        
        for char in word.lower():
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        
        node.is_end = True
        if product_id and product_id not in node.product_ids:
            node.product_ids.append(product_id)
        
        self.size += 1
    
    def search(self, word):
        """
        Search for exact word - O(m)
        Returns: True if word exists in trie
        """
        node = self._find_node(word.lower())
        return node is not None and node.is_end
    
    def _find_node(self, prefix):
        """Find node for given prefix - O(m)"""
        node = self.root
        
        for char in prefix:
            if char not in node.children:
                return None
            node = node.children[char]
        
        return node
    
    def starts_with(self, prefix):
        """
        Check if any word starts with prefix - O(m)
        """
        return self._find_node(prefix.lower()) is not None
    
    def autocomplete(self, prefix, max_results=10):
        """
        Get autocomplete suggestions for prefix - O(m + k)
        where m = prefix length, k = number of suggestions
        """
        node = self._find_node(prefix.lower())
        
        if node is None:
            return []
        
        suggestions = []
        self._collect_suggestions(node, prefix, suggestions)
        
        suggestions.sort(key=lambda x: x[1], reverse=True)
        return [(s[0], s[1]) for s in suggestions[:max_results]]
    
    def _collect_suggestions(self, node, current, suggestions):
        """Recursively collect all words from node - O(k * m)"""
        if node.is_end:
            suggestions.append((current, len(node.product_ids)))
        
        for char, child in node.children.items():
            self._collect_suggestions(child, current + char, suggestions)
    
    def get_products_by_prefix(self, prefix, max_results=10):
        """
        Get product IDs matching prefix - O(m + k)
        """
        node = self._find_node(prefix.lower())
        
        if node is None:
            return []
        
        if node.product_ids:
            return node.product_ids[:max_results]
        
        results = []
        self._collect_product_ids(node, results)
        return results[:max_results]
    
    def _collect_product_ids(self, node, results):
        """Collect all product IDs from subtree"""
        results.extend(node.product_ids)
        
        for child in node.children.values():
            self._collect_product_ids(child, results)
    
    def delete(self, word):
        """Delete word from trie - O(m)"""
        self._delete_helper(self.root, word.lower(), 0)
    
    def _delete_helper(self, node, word, depth):
        """Helper for recursive deletion"""
        if depth == len(word):
            node.is_end = False
            return len(node.children) == 0
        
        char = word[depth]
        if char not in node.children:
            return False
        
        child = node.children[char]
        should_delete_child = self._delete_helper(child, word, depth + 1)
        
        if should_delete_child:
            del node.children[char]
            return len(node.children) == 0 and not node.is_end
        
        return False


class ProductSearch:
    """
    Combined search system using Trie and Hash-based lookup.
    Time Complexities:
    - Autocomplete: O(m) 
    - Exact search: O(1) using hash table
    - Range search: O(log n) using binary search
    """
    def __init__(self):
        self.trie = Trie()
        self.products_hash = {}
        self.sorted_by_name = []
        self.sorted_by_price = []
    
    def index_product(self, product):
        """Index product for search - O(m) for trie, O(1) for hash"""
        product_id = product['id']
        
        self.products_hash[product_id] = product
        
        name = product.get('name', '')
        for word in name.split():
            if len(word) >= 2:
                self.trie.insert(word, product_id)
        
        category = product.get('category', '')
        if category:
            self.trie.insert(category, product_id)
    
    def rebuild_indexes(self):
        """Rebuild sorted indexes - O(n log n)"""
        self.sorted_by_name = sorted(
            self.products_hash.values(),
            key=lambda x: x.get('name', '')
        )
        self.sorted_by_price = sorted(
            self.products_hash.values(),
            key=lambda x: x.get('price', 0)
        )
    
    def search_by_id(self, product_id):
        """Hash-based product lookup - O(1)"""
        return self.products_hash.get(product_id)
    
    def search_by_name(self, name):
        """Exact name search using hash - O(1)"""
        for product in self.products_hash.values():
            if product.get('name', '').lower() == name.lower():
                return product
        return None
    
    def search_autocomplete(self, query, max_results=10):
        """Trie-based autocomplete - O(m + k)"""
        return self.trie.autocomplete(query.lower(), max_results)
    
    def search_by_prefix(self, prefix, max_results=10):
        """Search products by prefix - O(m + k)"""
        return self.trie.get_products_by_prefix(prefix, max_results)
    
    def search_by_price_range(self, min_price, max_price):
        """Binary search for price range - O(log n + k)"""
        from .sort import binary_search_range
        return binary_search_range(
            list(self.products_hash.values()),
            min_price,
            max_price,
            'price'
        )
    
    def get_all_products(self):
        """Get all products - O(n)"""
        return list(self.products_hash.values())


class SearchResultRanker:
    """
    Rank search results by relevance.
    Uses TF-IDF-like scoring based on match quality.
    """
    def __init__(self, search_engine):
        self.search_engine = search_engine
    
    def rank_results(self, query, products, boost_fields=None):
        """
        Rank products by relevance score - O(n * m)
        """
        if boost_fields is None:
            boost_fields = {'name': 3, 'category': 2, 'description': 1}
        
        query_lower = query.lower()
        query_words = set(query_lower.split())
        
        scored = []
        
        for product in products:
            score = 0
            
            name = product.get('name', '').lower()
            if query_lower in name:
                score += boost_fields['name'] * 10
            for word in query_words:
                if word in name:
                    score += boost_fields['name']
            
            category = product.get('category', '').lower()
            if query_lower in category:
                score += boost_fields['category'] * 5
            for word in query_words:
                if word in category:
                    score += boost_fields['category']
            
            description = product.get('description', '').lower()
            for word in query_words:
                if word in description:
                    score += boost_fields['description']
            
            scored.append((product, score))
        
        scored.sort(key=lambda x: x[1], reverse=True)
        return [p for p, s in scored]