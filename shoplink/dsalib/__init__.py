"""
Shoplink DSA Library - Enterprise Grade
Chapter 23 System Design - Custom Data Structures
"""

from .hash_table import HashTable, HashNode
from .stack import Stack, ActionHistory, BrowseHistory
from .queue import Queue, PriorityQueue, OrderProcessingQueue
from .heap import MaxHeap, MinHeap, TrendingProducts, PriceSortHeap
from .graph import Graph, ProductRecommendationGraph
from .sort import (
    merge_sort, quick_sort, 
    sort_products_by_price, sort_products_by_rating, sort_products_by_name,
    binary_search_product, binary_search_range, ProductCatalogSorter
)
from .search import Trie, TrieNode, ProductSearch, SearchResultRanker
from .avl_tree import AVLTree, AVLNode, ProductIndex, UserRankingTree
from .enterprise_search import RadixTrie, RadixNode, EnterpriseSearchEngine
from .flash_sale import (
    FlashSaleItem, FlashSaleQueue, FlashSaleManager,
    VIPTierSystem, DeliveryRouteOptimizer
)
from .advanced_search import (
    levenshtein_distance, fuzzy_search, phonetic_match,
    TrendingSearches, PersonalSearchRanker, FacetedSearch
)
from .cart_system import (
    CartItem, ShoppingCart, MultiCartManager,
    WishlistWithAlerts, PromoCodeSystem
)

__all__ = [
    # Core structures
    'HashTable', 'HashNode',
    'Stack', 'ActionHistory', 'BrowseHistory',
    'Queue', 'PriorityQueue', 'OrderProcessingQueue',
    'MaxHeap', 'MinHeap', 'TrendingProducts', 'PriceSortHeap',
    'Graph', 'ProductRecommendationGraph',
    'AVLTree', 'AVLNode', 'ProductIndex', 'UserRankingTree',
    'RadixTrie', 'RadixNode', 'EnterpriseSearchEngine',
    # Sorting & Search
    'merge_sort', 'quick_sort',
    'sort_products_by_price', 'sort_products_by_rating', 'sort_products_by_name',
    'binary_search_product', 'binary_search_range', 'ProductCatalogSorter',
    'Trie', 'TrieNode', 'ProductSearch', 'SearchResultRanker',
    'levenshtein_distance', 'fuzzy_search', 'phonetic_match',
    'TrendingSearches', 'PersonalSearchRanker', 'FacetedSearch',
    # E-commerce features
    'FlashSaleItem', 'FlashSaleQueue', 'FlashSaleManager',
    'VIPTierSystem', 'DeliveryRouteOptimizer',
    'CartItem', 'ShoppingCart', 'MultiCartManager',
    'WishlistWithAlerts', 'PromoCodeSystem'
]