"""
Sorting Algorithms (O(n log n)) for Product Catalog
Shoplink DSA Library
Implements: Merge Sort, Quick Sort with complexity analysis
"""

def merge_sort(arr, key=None, reverse=False):
    """
    Merge Sort - O(n log n) time, O(n) space
    Stable sorting algorithm - preserves order of equal elements
    
    Use cases: sorting product catalog by price/rating/name
    """
    if len(arr) <= 1:
        return arr
    
    mid = len(arr) // 2
    left = merge_sort(arr[:mid], key, reverse)
    right = merge_sort(arr[mid:], key, reverse)
    
    return _merge(left, right, key, reverse)


def _merge(left, right, key, reverse):
    """Merge two sorted arrays - O(n)"""
    result = []
    i = j = 0
    
    while i < len(left) and j < len(right):
        left_val = left[i][key] if key else left[i]
        right_val = right[j][key] if key else right[j]
        
        if (left_val <= right_val and not reverse) or (left_val > right_val and reverse):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def quick_sort(arr, low=0, high=None, key=None, reverse=False):
    """
    Quick Sort - O(n log n) average, O(n²) worst case
    Space: O(log n) for recursion stack
    
    Use cases: sorting product catalog, in-memory sorting
    """
    if high is None:
        high = len(arr) - 1
    
    if low < high:
        pivot_idx = _partition(arr, low, high, key, reverse)
        quick_sort(arr, low, pivot_idx - 1, key, reverse)
        quick_sort(arr, pivot_idx + 1, high, key, reverse)
    
    return arr


def _partition(arr, low, high, key, reverse):
    """Partition array around pivot - O(n)"""
    pivot_val = arr[high][key] if key else arr[high]
    
    i = low - 1
    
    for j in range(low, high):
        current_val = arr[j][key] if key else arr[j]
        
        if (current_val <= pivot_val and not reverse) or (current_val > pivot_val and reverse):
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1


def sort_products_by_price(products, ascending=True):
    """
    Sort products by price using merge sort - O(n log n)
    """
    return merge_sort(products, key='price', reverse=not ascending)


def sort_products_by_rating(products, ascending=False):
    """
    Sort products by rating using quick sort - O(n log n)
    """
    return quick_sort(products.copy(), key='rating', reverse=not ascending)


def sort_products_by_name(products, ascending=True):
    """
    Sort products by name alphabetically - O(n log n)
    """
    return merge_sort(products, key='name', reverse=not ascending)


def sort_products_by_name_native(products, ascending=True):
    """Python's Timsort - O(n log n) in practice, O(n) best"""
    return sorted(products, key=lambda x: x.get('name', ''), reverse=not ascending)


class ProductCatalogSorter:
    """
    Product catalog sorting with multiple criteria support.
    Time Complexity: O(n log n) for all sort operations
    """
    def __init__(self, products):
        self.products = products
    
    def sort_by(self, attribute, ascending=True):
        """
        Sort by specified attribute - O(n log n)
        
        Attributes: price, rating, name, views, sales
        """
        if attribute == 'price':
            return sort_products_by_price(self.products, ascending)
        elif attribute == 'rating':
            return sort_products_by_rating(self.products, not ascending)
        elif attribute == 'name':
            return sort_products_by_name(self.products, ascending)
        else:
            return merge_sort(self.products, key=attribute, reverse=not ascending)
    
    def sort_by_multiple(self, attributes):
        """
        Sort by multiple attributes (priority order) - O(n log n * k)
        where k = number of attributes
        """
        result = self.products
        
        for attr, ascending in reversed(attributes):
            result = merge_sort(result, key=attr, reverse=not ascending)
        
        return result


def binary_search_product(products, target_price, key='price'):
    """
    Binary Search - O(log n) time, O(1) space
    Requires sorted array by the search key
    
    Use cases: price-based product search, finding products in price range
    """
    sorted_products = sorted(products, key=lambda x: x[key])
    
    left, right = 0, len(sorted_products) - 1
    
    while left <= right:
        mid = (left + right) // 2
        mid_price = sorted_products[mid][key]
        
        if mid_price == target_price:
            return mid
        elif mid_price < target_price:
            left = mid + 1
        else:
            right = mid - 1
    
    return -1


def binary_search_range(products, min_price, max_price, key='price'):
    """
    Find all products in price range using binary search - O(log n + k)
    where k = number of products in range
    """
    sorted_products = sorted(products, key=lambda x: x[key])
    
    left, right = 0, len(sorted_products) - 1
    
    while left <= right:
        mid = (left + right) // 2
        if sorted_products[mid][key] >= min_price:
            right = mid - 1
        else:
            left = mid + 1
    
    start = left
    
    left, right = 0, len(sorted_products) - 1
    while left <= right:
        mid = (left + right) // 2
        if sorted_products[mid][key] <= max_price:
            left = mid + 1
        else:
            right = mid - 1
    
    end = right
    
    return sorted_products[start:end + 1] if start <= end else []