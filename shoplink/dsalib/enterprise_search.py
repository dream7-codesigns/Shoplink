"""
Enhanced Trie (Radix Tree) for Enterprise Search
Shoplink DSA Library
Space: O(ALPHABET_SIZE * total_chars), Time: O(m) per operation
"""

class RadixNode:
    """Compressed trie node"""
    def __init__(self):
        self.children = {}
        self.is_end = False
        self.product_ids = []
        self.frequency = 0
        self.prefix = ''

class RadixTrie:
    """
    Compressed Trie (Radix Tree) for product search.
    Optimized for: autocomplete, prefix matching, frequency-based ranking
    """
    def __init__(self):
        self.root = RadixNode()
        self.size = 0
    
    def insert(self, word, product_id=None, frequency=1):
        """Insert word with compression - O(m)"""
        node = self.root
        i = 0
        
        while i < len(word):
            char = word[i]
            
            if char in node.children:
                child = node.children[char]
                common_len = self._common_prefix_length(word[i:], child.prefix)
                
                if common_len == len(child.prefix):
                    i += common_len
                    node = child
                else:
                    self._split_node(node, char, child, common_len)
                    break
            else:
                new_node = RadixNode()
                new_node.prefix = word[i:]
                new_node.is_end = True
                if product_id:
                    new_node.product_ids = [product_id]
                    new_node.frequency = frequency
                node.children[char] = new_node
                self.size += 1
                return
            
            if i >= len(word):
                break
        
        if i == len(word):
            if not node.is_end:
                self.size += 1
            node.is_end = True
            if product_id:
                if product_id not in node.product_ids:
                    node.product_ids.append(product_id)
                node.frequency += frequency
    
    def _common_prefix_length(self, s1, s2):
        length = min(len(s1), len(s2))
        for i in range(length):
            if s1[i] != s2[i]:
                return i
        return length
    
    def _split_node(self, parent, char, child, split_at):
        new_prefix = child.prefix[:split_at]
        remaining = child.prefix[split_at:]
        
        new_node = RadixNode()
        new_node.prefix = new_prefix
        new_node.children[remaining[0]] = child
        child.prefix = remaining
        
        parent.children[char] = new_node
    
    def search(self, word):
        """Exact search - O(m)"""
        node = self._find_node(word.lower())
        return node and node.is_end
    
    def _find_node(self, prefix):
        """Find node for prefix - O(m)"""
        node = self.root
        i = 0
        
        while i < len(prefix):
            char = prefix[i]
            if char not in node.children:
                return None
            
            child = node.children[char]
            common = self._common_prefix_length(prefix[i:], child.prefix)
            
            if common < len(child.prefix):
                return None
            
            i += common
            node = child
        
        return node
    
    def autocomplete(self, prefix, max_results=10):
        """Get autocomplete suggestions - O(m + k)"""
        node = self._find_node(prefix.lower())
        
        if not node:
            return []
        
        suggestions = []
        self._collect_all(node, prefix, suggestions)
        
        suggestions.sort(key=lambda x: (x[1], x[2]), reverse=True)
        return [(s[0], s[1]) for s in suggestions[:max_results]]
    
    def _collect_all(self, node, current, suggestions):
        if node.is_end:
            suggestions.append((current + node.prefix, node.frequency, len(node.product_ids)))
        
        for child in node.children.values():
            self._collect_all(child, current + child.prefix, suggestions)
    
    def get_products_by_prefix(self, prefix, max_results=20):
        """Get product IDs matching prefix - O(m + k)"""
        node = self._find_node(prefix.lower())
        
        if not node:
            return []
        
        results = []
        self._collect_products(node, results)
        return results[:max_results]
    
    def _collect_products(self, node, results):
        if node.product_ids:
            results.extend(node.product_ids)
        
        for child in node.children.values():
            self._collect_products(child, results)
    
    def delete(self, word):
        """Delete word - O(m)"""
        self._delete_recursive(self.root, word.lower(), 0, None, None)
    
    def _delete_recursive(self, node, word, depth, parent, char_to_parent):
        if depth == len(word):
            if node.is_end:
                node.is_end = False
                node.product_ids = []
                node.frequency = 0
                self.size -= 1
            return len(node.children) == 0
        
        char = word[depth]
        if char not in node.children:
            return False
        
        should_delete = self._delete_recursive(node.children[char], word, depth + 1, node, char)
        
        if should_delete:
            del node.children[char]
            return len(node.children) == 0 and not node.is_end
        
        return False


class EnterpriseSearchEngine:
    """
    Enterprise search with multiple index types.
    Combines: Trie (prefix), Hash (exact), AVL (range)
    """
    def __init__(self):
        self.trie = RadixTrie()
        self.exact_index = {}
        self.category_index = {}
        self.brand_index = {}
    
    def index_product(self, product):
        """Index product for search - O(m)"""
        product_id = product['id']
        
        self.exact_index[product_id] = product
        
        name = product.get('name', '').lower()
        for word in name.split():
            if len(word) >= 2:
                self.trie.insert(word, product_id)
        
        category = product.get('category', '').lower()
        if category:
            if category not in self.category_index:
                self.category_index[category] = []
            self.category_index[category].append(product_id)
        
        brand = product.get('brand', '').lower()
        if brand:
            if brand not in self.brand_index:
                self.brand_index[brand] = []
            self.brand_index[brand].append(product_id)
    
    def search_exact(self, product_id):
        """Exact ID lookup - O(1)"""
        return self.exact_index.get(product_id)
    
    def search_by_category(self, category):
        """Category search - O(1)"""
        return [self.exact_index[pid] for pid in self.category_index.get(category.lower(), [])]
    
    def search_by_brand(self, brand):
        """Brand search - O(1)"""
        return [self.exact_index[pid] for pid in self.brand_index.get(brand.lower(), [])]
    
    def search_prefix(self, prefix, max_results=20):
        """Prefix search - O(m + k)"""
        product_ids = self.trie.get_products_by_prefix(prefix, max_results)
        return [self.exact_index[pid] for pid in product_ids if pid in self.exact_index]
    
    def autocomplete(self, query, max_results=10):
        """Autocomplete with frequency ranking - O(m + k)"""
        return self.trie.autocomplete(query.lower(), max_results)