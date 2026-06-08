"""
Advanced Search with Fuzzy Matching
Shoplink DSA Library
"""

def levenshtein_distance(s1, s2):
    """
    Edit distance algorithm for fuzzy search.
    Time: O(m*n), Space: O(min(m,n))
    """
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    
    if len(s2) == 0:
        return len(s1)
    
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]


def fuzzy_search(query, products, max_distance=3, max_results=20):
    """
    Fuzzy search with edit distance.
    Returns products matching within max_distance edits.
    """
    query_lower = query.lower()
    results = []
    
    for product in products:
        name = product.get('name', '').lower()
        
        # Direct substring match
        if query_lower in name:
            results.append((product, 0))
            continue
        
        # Check each word
        words = name.split()
        best_distance = float('inf')
        
        for word in words:
            dist = levenshtein_distance(query_lower, word)
            best_distance = min(best_distance, dist)
        
        # Also check category and brand
        category = product.get('category', '').lower()
        brand = product.get('brand', '').lower()
        
        for text in [category, brand]:
            for word in text.split():
                dist = levenshtein_distance(query_lower, word)
                best_distance = min(best_distance, dist)
        
        if best_distance <= max_distance:
            results.append((product, best_distance))
    
    # Sort by distance, then by rating
    results.sort(key=lambda x: (x[1], -x[0].get('rating', 0)))
    return [p for p, d in results[:max_results]]


def phonetic_match(query, products):
    """
    Voice search simulation - phonetic matching.
    Uses Soundex-like algorithm for pronunciation matching.
    """
    def soundex(word):
        if not word:
            return ""
        
        word = word.upper()
        first_letter = word[0]
        
        mapping = {
            'BFPV': '1', 'CGJKQSXZ': '2', 'DT': '3',
            'L': '4', 'MN': '5', 'R': '6'
        }
        
        result = [first_letter]
        prev_code = ''
        
        for char in word[1:]:
            for key, value in mapping.items():
                if char in key:
                    if value != prev_code:
                        result.append(value)
                        prev_code = value
                    break
        
        while len(result) < 4:
            result.append('0')
        
        return ''.join(result[:4])
    
    query_code = soundex(query.lower())
    results = []
    
    for product in products:
        name = product.get('name', '').lower()
        
        for word in name.split():
            if soundex(word) == query_code:
                results.append(product)
                break
    
    return results


class TrendingSearches:
    """
    Queue-based trending searches with moving window.
    """
    def __init__(self, window_size=100):
        self.window_size = window_size
        self.searches = []
        self.counts = {}
    
    def record_search(self, query):
        """Record search query - O(1)"""
        query_lower = query.lower().strip()
        
        if query_lower in self.counts:
            self.counts[query_lower] += 1
        else:
            self.counts[query_lower] = 1
        
        if query_lower not in self.searches:
            self.searches.append(query_lower)
            
            if len(self.searches) > self.window_size:
                removed = self.searches.pop(0)
                if removed in self.counts:
                    del self.counts[removed]
    
    def get_trending(self, k=10):
        """Get top k trending searches - O(n log n)"""
        sorted_searches = sorted(
            self.counts.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        return sorted_searches[:k]


class PersonalSearchRanker:
    """
    Personalized ranking based on user history graph.
    """
    def __init__(self):
        self.user_search_history = {}
        self.category_preferences = {}
        self.brand_preferences = {}
    
    def record_search(self, user_id, query, product_clicked=None):
        """Record user search - O(1)"""
        if user_id not in self.user_search_history:
            self.user_search_history[user_id] = []
        
        self.user_search_history[user_id].append({
            'query': query.lower(),
            'timestamp': len(self.user_search_history[user_id])
        })
        
        if product_clicked:
            self._update_preferences(user_id, product_clicked)
    
    def _update_preferences(self, user_id, product):
        """Update user preferences from clicked product"""
        category = product.get('category', '').lower()
        brand = product.get('brand', '').lower()
        
        if user_id not in self.category_preferences:
            self.category_preferences[user_id] = {}
        
        if category:
            self.category_preferences[user_id][category] = \
                self.category_preferences[user_id].get(category, 0) + 1
        
        if user_id not in self.brand_preferences:
            self.brand_preferences[user_id] = {}
        
        if brand:
            self.brand_preferences[user_id][brand] = \
                self.brand_preferences[user_id].get(brand, 0) + 1
    
    def rank_results(self, user_id, products):
        """Rank products based on user preferences"""
        if not user_id or user_id not in self.category_preferences:
            return products
        
        cat_prefs = self.category_preferences.get(user_id, {})
        brand_prefs = self.brand_preferences.get(user_id, {})
        
        scored = []
        for product in products:
            score = 0
            
            category = product.get('category', '').lower()
            brand = product.get('brand', '').lower()
            
            score += cat_prefs.get(category, 0) * 10
            score += brand_prefs.get(brand, 0) * 5
            score += product.get('rating', 0) * 2
            
            scored.append((product, score))
        
        scored.sort(key=lambda x: x[1], reverse=True)
        return [p for p, s in scored]


class FacetedSearch:
    """
    Faceted search with multiple filter dimensions.
    """
    def __init__(self):
        self.filters = {
            'price': [],
            'brand': set(),
            'rating': 0,
            'category': None,
            'in_stock': False
        }
    
    def set_price_range(self, min_price, max_price):
        self.filters['price'] = [min_price, max_price]
    
    def set_brands(self, brands):
        self.filters['brand'] = set(brands)
    
    def set_min_rating(self, rating):
        self.filters['rating'] = rating
    
    def set_category(self, category):
        self.filters['category'] = category
    
    def set_in_stock(self, in_stock):
        self.filters['in_stock'] = in_stock
    
    def apply(self, products):
        """Apply all filters - O(n)"""
        results = products
        
        # Price range
        if self.filters['price']:
            min_p, max_p = self.filters['price']
            results = [p for p in results 
                      if min_p <= p.get('price', 0) <= max_p]
        
        # Brands
        if self.filters['brand']:
            results = [p for p in results 
                      if p.get('brand', '').lower() in self.filters['brand']]
        
        # Rating
        if self.filters['rating']:
            results = [p for p in results 
                      if p.get('rating', 0) >= self.filters['rating']]
        
        # Category
        if self.filters['category']:
            results = [p for p in results 
                      if p.get('category', '') == self.filters['category']]
        
        # In stock
        if self.filters['in_stock']:
            results = [p for p in results if p.get('stock', 0) > 0]
        
        return results
    
    def reset(self):
        self.filters = {
            'price': [],
            'brand': set(),
            'rating': 0,
            'category': None,
            'in_stock': False
        }