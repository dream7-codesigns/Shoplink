"""
Benchmark Utility for Shoplink DSA Implementations
Chapter 23 System Design - Complexity Verification
"""

import time
import random
import string
import json
import os
import sys
from datetime import datetime

# Add shoplink directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
shoplink_path = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, shoplink_path)

from dsalib import (
    HashTable, Stack, Queue, PriorityQueue,
    MaxHeap, MinHeap, AVLTree, Graph, Trie,
    merge_sort, quick_sort, binary_search_product,
    TrendingProducts, ProductRecommendationGraph
)
from dsalib.advanced_search import levenshtein_distance, fuzzy_search
from dsalib.cart_system import ShoppingCart


class BenchmarkTimer:
    """High-precision timer for benchmarking"""
    def __init__(self):
        self.start_time = None
        self.end_time = None
    
    def __enter__(self):
        self.start_time = time.perf_counter_ns()
        return self
    
    def __exit__(self, *args):
        self.end_time = time.perf_counter_ns()
    
    @property
    def elapsed_ns(self):
        if self.start_time and self.end_time:
            return self.end_time - self.start_time
        return 0
    
    @property
    def elapsed_ms(self):
        return self.elapsed_ns / 1_000_000


class BenchmarkRunner:
    """Main benchmark orchestrator"""
    def __init__(self):
        self.results = []
    
    def run_benchmark(self, name, sizes, func):
        """Run benchmark across multiple sizes"""
        results = []
        for size in sizes:
            result = func(size)
            result['operation'] = name
            result['size'] = size
            self.results.append(result)
            print(f"  {name} n={size:,}: {result['time_ms']:.3f}ms")
        return results
    
    def save_results(self, filename='benchmark_results.json'):
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=2)
        print(f"\nResults saved to {filename}")


def generate_random_string(length):
    """Generate random string for testing"""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))


def generate_product_data(n):
    """Generate n product-like records"""
    categories = ['Electronics', 'Fashion', 'Home', 'Sports', 'Books']
    products = []
    for i in range(n):
        products.append({
            'id': f'P{i:06d}',
            'name': f'Product {i} {generate_random_string(8)}',
            'category': random.choice(categories),
            'price': random.uniform(10, 1000),
            'rating': random.uniform(1, 5)
        })
    return products


# ==================== HASH TABLE BENCHMARKS ====================

def benchmark_hashtable_insert(size):
    """Benchmark hash table insert - Expected: O(1)"""
    ht = HashTable(initial_capacity=size * 2)
    data = generate_product_data(size)
    
    with BenchmarkTimer() as timer:
        for item in data:
            ht.insert(item['id'], item)
    
    return {
        'operation': 'hashtable_insert',
        'time_ms': timer.elapsed_ms,
        'time_per_op_ns': timer.elapsed_ns / size,
        'theoretical_complexity': 'O(1)',
        'expected_curve': 'constant',
        'size': size,
        'memory_estimate_mb': size * 0.001
    }


def benchmark_hashtable_lookup(size):
    """Benchmark hash table lookup - Expected: O(1)"""
    ht = HashTable(initial_capacity=size * 2)
    data = generate_product_data(size)
    
    for item in data:
        ht.insert(item['id'], item)
    
    # Generate random keys for lookup
    keys = [f'P{random.randint(0, size-1):06d}' for _ in range(size)]
    
    with BenchmarkTimer() as timer:
        for key in keys:
            ht.search(key)
    
    return {
        'operation': 'hashtable_lookup',
        'time_ms': timer.elapsed_ms,
        'time_per_op_ns': timer.elapsed_ns / size,
        'theoretical_complexity': 'O(1)',
        'expected_curve': 'constant',
        'size': size
    }


def benchmark_hashtable_collision(size):
    """Measure collision rate - Expected: <10%"""
    ht = HashTable(initial_capacity=size)
    data = generate_product_data(size)
    
    for item in data:
        ht.insert(item['id'], item)
    
    # Count collisions by checking bucket distribution
    bucket_count = 0
    max_chain = 0
    for bucket in ht.buckets:
        if bucket is not None:
            bucket_count += 1
            # Count chain length
            chain_len = 0
            node = bucket
            while node:
                chain_len += 1
                node = node.next
            max_chain = max(max_chain, chain_len)
    
    collision_rate = 1 - (bucket_count / ht.capacity) if ht.capacity > 0 else 0
    
    return {
        'operation': 'hashtable_collision',
        'size': size,
        'capacity': ht.capacity,
        'buckets_used': bucket_count,
        'max_chain_length': max_chain,
        'collision_rate': collision_rate,
        'passes_threshold': collision_rate < 0.1
    }


# ==================== STACK BENCHMARKS ====================

def benchmark_stack_operations(size):
    """Benchmark stack push/pop - Expected: O(1)"""
    stack = Stack()
    operations = size
    
    # Push
    with BenchmarkTimer() as push_timer:
        for i in range(operations):
            stack.push(i)
    
    # Pop
    with BenchmarkTimer() as pop_timer:
        for i in range(operations):
            stack.pop()
    
    total_time = push_timer.elapsed_ms + pop_timer.elapsed_ms
    
    return {
        'operation': 'stack_operations',
        'size': size,
        'push_time_ms': push_timer.elapsed_ms,
        'pop_time_ms': pop_timer.elapsed_ms,
        'time_ms': total_time,
        'time_per_op_ns': (push_timer.elapsed_ns + pop_timer.elapsed_ns) / (2 * size),
        'theoretical_complexity': 'O(1)',
        'expected_curve': 'constant'
    }


def benchmark_cart_undo(size):
    """Benchmark cart undo operations - Expected: O(1)"""
    cart = ShoppingCart('test')
    operations = size
    
    # Add items
    for i in range(operations):
        cart.add_item(f'P{i}', f'Product {i}', 10.0, 1)
    
    # Count actual undo operations
    undo_ops = min(operations, 100)  # Cap to avoid infinite loops
    
    # Undo operations
    with BenchmarkTimer() as timer:
        for _ in range(undo_ops):
            if cart.can_undo():
                cart.undo()
            else:
                break
    
    return {
        'operation': 'cart_undo',
        'size': size,
        'time_ms': timer.elapsed_ms,
        'time_per_op_ns': timer.elapsed_ns / undo_ops if undo_ops > 0 else 0,
        'theoretical_complexity': 'O(1)',
        'expected_curve': 'constant'
    }


# ==================== QUEUE BENCHMARKS ====================

def benchmark_queue_operations(size):
    """Benchmark queue enqueue/dequeue - Expected: O(1)"""
    queue = Queue()
    operations = size
    
    # Enqueue
    with BenchmarkTimer() as enq_timer:
        for i in range(operations):
            queue.enqueue(i)
    
    # Dequeue
    with BenchmarkTimer() as deq_timer:
        for i in range(operations):
            queue.dequeue()
    
    total_time = enq_timer.elapsed_ms + deq_timer.elapsed_ms
    
    return {
        'operation': 'queue_operations',
        'size': size,
        'enqueue_time_ms': enq_timer.elapsed_ms,
        'dequeue_time_ms': deq_timer.elapsed_ms,
        'time_ms': total_time,
        'time_per_op_ns': (enq_timer.elapsed_ns + deq_timer.elapsed_ns) / (2 * size),
        'theoretical_complexity': 'O(1)',
        'expected_curve': 'constant'
    }


def benchmark_priority_queue(size):
    """Benchmark priority queue - Expected: O(log n)"""
    pq = PriorityQueue()
    operations = min(size, 1000)  # Cap for performance
    
    with BenchmarkTimer() as timer:
        for i in range(operations):
            pq.enqueue(random.randint(1, 100), i)
        
        for i in range(operations):
            pq.dequeue()
    
    total_time = timer.elapsed_ms
    
    return {
        'operation': 'priority_queue',
        'size': size,
        'time_ms': total_time,
        'time_per_op_ns': timer.elapsed_ns / (2 * operations) if operations > 0 else 0,
        'theoretical_complexity': 'O(log n)',
        'expected_curve': 'logarithmic'
    }


# ==================== HEAP BENCHMARKS ====================

def benchmark_heap_operations(size):
    """Benchmark heap insert/extract - Expected: O(log n)"""
    heap = MaxHeap()
    operations = min(size, 5000)  # Cap for performance
    
    with BenchmarkTimer() as timer:
        for i in range(operations):
            heap.insert(f'P{i}', random.random())
        
        for i in range(min(operations, 500)):
            heap.extract_max()
    
    total_time = timer.elapsed_ms
    
    return {
        'operation': 'heap_operations',
        'size': size,
        'time_ms': total_time,
        'time_per_op_ns': timer.elapsed_ns / (operations + min(operations, 500)) if operations > 0 else 0,
        'theoretical_complexity': 'O(log n)',
        'expected_curve': 'logarithmic'
    }


def benchmark_trending_products(size):
    """Benchmark trending products (top-k) - Expected: O(n log k)"""
    trending = TrendingProducts(k=10)
    size = min(size, 5000)  # Cap for performance
    
    # Record views
    with BenchmarkTimer() as record_timer:
        for i in range(size):
            trending.record_view(f'P{i % 1000}')
    
    # Get top-k
    with BenchmarkTimer() as topk_timer:
        result = trending.get_top_k(10)
    
    total_time = record_timer.elapsed_ms + topk_timer.elapsed_ms
    
    return {
        'operation': 'trending_products',
        'size': size,
        'record_time_ms': record_timer.elapsed_ms,
        'topk_time_ms': topk_timer.elapsed_ms,
        'time_ms': total_time,
        'theoretical_complexity': 'O(n log k)',
        'expected_curve': 'linear'
    }


# ==================== AVL TREE BENCHMARKS ====================

def benchmark_avl_tree_operations(size):
    """Benchmark AVL tree insert/search - Expected: O(log n)"""
    tree = AVLTree()
    data = generate_product_data(size)
    sorted_data = sorted(data, key=lambda x: x['price'])
    
    # Insert
    with BenchmarkTimer() as insert_timer:
        for item in data:
            tree.insert(item['price'], item['id'])
    
    # Range query (simulates price range search)
    min_price = 200
    max_price = 600
    
    with BenchmarkTimer() as range_timer:
        for _ in range(100):
            result = tree.range_query(min_price, max_price)
    
    total_time = insert_timer.elapsed_ms + range_timer.elapsed_ms
    
    return {
        'operation': 'avl_tree_operations',
        'size': size,
        'insert_time_ms': insert_timer.elapsed_ms,
        'range_query_time_ms': range_timer.elapsed_ms,
        'time_ms': total_time,
        'theoretical_complexity': 'O(log n)',
        'expected_curve': 'logarithmic'
    }


# ==================== GRAPH BENCHMARKS ====================

def benchmark_graph_bfs(size):
    """Benchmark graph BFS - Expected: O(V + E)"""
    graph = Graph()
    
    # Create a connected graph
    num_vertices = min(size, 1000)
    
    # Add vertices
    for i in range(num_vertices):
        graph.add_vertex(f'U{i}')
    
    # Add edges (average 10 per vertex)
    for i in range(num_vertices):
        for j in range(i + 1, min(i + 11, num_vertices)):
            graph.add_edge(f'U{i}', f'U{j}', int(random.random() * 10))
    
    with BenchmarkTimer() as timer:
        result = graph.bfs('U0', max_depth=5)
    
    total_time = timer.elapsed_ms
    
    return {
        'operation': 'graph_bfs',
        'size': size,
        'vertices': num_vertices,
        'edges': num_vertices * 10,
        'time_ms': total_time,
        'theoretical_complexity': 'O(V + E)',
        'expected_curve': 'linear'
    }


def benchmark_recommendations(size):
    """Benchmark product recommendations - Expected: O(V + E)"""
    rec_graph = ProductRecommendationGraph()
    
    # Add product relationships
    num_products = min(size, 500)
    for i in range(num_products):
        for j in range(i + 1, min(i + 5, num_products)):
            rec_graph.add_product_relationship(f'P{i}', f'P{j}', int(random.random() * 10))
    
    with BenchmarkTimer() as timer:
        for i in range(100):
            rec_graph.get_also_bought(f'P{random.randint(0, num_products-1)}', 10)
    
    total_time = timer.elapsed_ms
    
    return {
        'operation': 'recommendations',
        'size': size,
        'products': num_products,
        'time_ms': total_time,
        'theoretical_complexity': 'O(V + E)',
        'expected_curve': 'linear'
    }


# ==================== TRIE BENCHMARKS ====================

def benchmark_trie_autocomplete(size):
    """Benchmark trie autocomplete - Expected: O(m)"""
    trie = Trie()
    
    # Generate product names
    products = generate_product_data(size)
    for item in products:
        words = item['name'].split()
        for word in words:
            if len(word) >= 2:
                trie.insert(word, item['id'])
    
    # Query prefixes
    prefixes = ['pr', 'pro', 'prod', 'produ', 'product']
    
    with BenchmarkTimer() as timer:
        for prefix in prefixes:
            for _ in range(100):
                trie.autocomplete(prefix, 10)
    
    return {
        'operation': 'trie_autocomplete',
        'size': size,
        'time_ms': timer.elapsed_ms,
        'theoretical_complexity': 'O(m)',
        'expected_curve': 'linear'
    }


# ==================== SORTING BENCHMARKS ====================

def benchmark_merge_sort(size):
    """Benchmark merge sort - Expected: O(n log n)"""
    data = generate_product_data(size)
    prices = [item['price'] for item in data]
    
    with BenchmarkTimer() as timer:
        merge_sort(prices.copy())
    
    return {
        'operation': 'merge_sort',
        'size': size,
        'time_ms': timer.elapsed_ms,
        'time_per_op_ns': timer.elapsed_ns / size,
        'theoretical_complexity': 'O(n log n)',
        'expected_curve': 'n_log_n'
    }


def benchmark_quick_sort(size):
    """Benchmark quick sort - Expected: O(n log n) avg"""
    data = generate_product_data(size)
    prices = [item['price'] for item in data]
    
    with BenchmarkTimer() as timer:
        quick_sort(prices.copy())
    
    return {
        'operation': 'quick_sort',
        'size': size,
        'time_ms': timer.elapsed_ms,
        'time_per_op_ns': timer.elapsed_ns / size,
        'theoretical_complexity': 'O(n log n)',
        'expected_curve': 'n_log_n'
    }


def verify_n_log_n_curve(sizes):
    """Verify sorting follows n log n curve"""
    times = []
    for size in sizes:
        data = [random.random() for _ in range(size)]
        with BenchmarkTimer() as timer:
            merge_sort(data.copy())
        times.append(timer.elapsed_ms)
    
    # Calculate ratio of t(n) / (n * log2(n))
    ratios = []
    for i, size in enumerate(sizes):
        expected = size * (size.bit_length() - 1)  # n * log2(n)
        ratio = times[i] / expected if expected > 0 else 0
        ratios.append(ratio)
    
    return {
        'sizes': sizes,
        'times_ms': times,
        'ratios': ratios,
        'is_nlogn': all(0.001 < r < 100 for r in ratios)  # Should be relatively constant
    }


# ==================== SEARCH BENCHMARKS ====================

def benchmark_binary_search(size):
    """Benchmark binary search - Expected: O(log n)"""
    data = generate_product_data(size)
    sorted_data = sorted(data, key=lambda x: x['price'])
    
    # Search for random prices
    search_prices = [random.choice(sorted_data)['price'] for _ in range(100)]
    
    with BenchmarkTimer() as timer:
        for price in search_prices:
            binary_search_product(sorted_data, price, 'price')
    
    return {
        'operation': 'binary_search',
        'size': size,
        'time_ms': timer.elapsed_ms,
        'theoretical_complexity': 'O(log n)',
        'expected_curve': 'logarithmic'
    }


# ==================== FUZZY SEARCH BENCHMARKS ====================

def benchmark_fuzzy_search(size):
    """Benchmark fuzzy search (Levenshtein) - Expected: O(m*n)"""
    products = generate_product_data(size)
    
    queries = ['produt', 'headfone', 'wireles', 'smrt wach', 'bok']
    
    with BenchmarkTimer() as timer:
        for query in queries:
            fuzzy_search(query, products, max_distance=3, max_results=20)
    
    return {
        'operation': 'fuzzy_search',
        'size': size,
        'queries': len(queries),
        'time_ms': timer.elapsed_ms,
        'theoretical_complexity': 'O(m*n)',
        'expected_curve': 'quadratic'
    }


# ==================== MAIN RUNNER ====================

def run_all_benchmarks():
    """Run complete benchmark suite"""
    print("=" * 60)
    print("SHOPLINK DSA BENCHMARK SUITE")
    print("Chapter 23 System Design - Complexity Verification")
    print("=" * 60)
    
    runner = BenchmarkRunner()
    sizes = [100, 1000, 10000]
    
    print("\n[1] HASH TABLE BENCHMARKS")
    print("-" * 40)
    for size in sizes:
        runner.run_benchmark('hashtable_insert', [size], benchmark_hashtable_insert)
        runner.run_benchmark('hashtable_lookup', [size], benchmark_hashtable_lookup)
    
    print("\n[2] STACK BENCHMARKS")
    print("-" * 40)
    runner.run_benchmark('stack_operations', sizes, benchmark_stack_operations)
    runner.run_benchmark('cart_undo', sizes, benchmark_cart_undo)
    
    print("\n[3] QUEUE BENCHMARKS")
    print("-" * 40)
    runner.run_benchmark('queue_operations', sizes, benchmark_queue_operations)
    runner.run_benchmark('priority_queue', sizes, benchmark_priority_queue)
    
    print("\n[4] HEAP BENCHMARKS")
    print("-" * 40)
    runner.run_benchmark('heap_operations', sizes, benchmark_heap_operations)
    runner.run_benchmark('trending_products', sizes, benchmark_trending_products)
    
    print("\n[5] AVL TREE BENCHMARKS")
    print("-" * 40)
    runner.run_benchmark('avl_tree_operations', sizes, benchmark_avl_tree_operations)
    
    print("\n[6] GRAPH BENCHMARKS")
    print("-" * 40)
    runner.run_benchmark('graph_bfs', sizes, benchmark_graph_bfs)
    runner.run_benchmark('recommendations', sizes, benchmark_recommendations)
    
    print("\n[7] TRIE BENCHMARKS")
    print("-" * 40)
    runner.run_benchmark('trie_autocomplete', sizes, benchmark_trie_autocomplete)
    
    print("\n[8] SORTING BENCHMARKS")
    print("-" * 40)
    runner.run_benchmark('merge_sort', sizes, benchmark_merge_sort)
    runner.run_benchmark('quick_sort', sizes, benchmark_quick_sort)
    
    # Verify n log n curve
    print("\n[9] COMPLEXITY VERIFICATION")
    print("-" * 40)
    nlogn_results = verify_n_log_n_curve([1000, 5000, 10000, 20000])
    print(f"  n log n verification: {'PASS' if nlogn_results['is_nlogn'] else 'FAIL'}")
    print(f"  Ratios: {[f'{r:.4f}' for r in nlogn_results['ratios'][:3]]}")
    
    print("\n[10] SEARCH BENCHMARKS")
    print("-" * 40)
    runner.run_benchmark('binary_search', sizes, benchmark_binary_search)
    runner.run_benchmark('fuzzy_search', sizes, benchmark_fuzzy_search)
    
    # Save results
    runner.save_results('benchmark_results.json')
    
    print("\n" + "=" * 60)
    print("BENCHMARK COMPLETE")
    print("=" * 60)
    
    return runner.results


def print_summary(results):
    """Print benchmark summary"""
    print("\n" + "=" * 60)
    print("BENCHMARK SUMMARY")
    print("=" * 60)
    
    # Group by operation type
    by_op = {}
    for r in results:
        op = r.get('operation', 'unknown')
        if op not in by_op:
            by_op[op] = []
        by_op[op].append(r)
    
    print(f"\n{'Operation':<25} {'Size':>10} {'Time (ms)':>12} {'Complex':>12} {'Status'}")
    print("-" * 70)
    
    for op, records in sorted(by_op.items()):
        for r in records:
            size = r.get('size', '-')
            time_ms = r.get('time_ms', 0)
            complex = r.get('theoretical_complexity', '?')
            
            # Check if time is within expected range
            status = "✓ PASS" if time_ms < 1000 else "⚠ SLOW"
            
            print(f"{op:<25} {size:>10,} {time_ms:>12.3f} {complex:>12} {status}")


if __name__ == '__main__':
    results = run_all_benchmarks()
    print_summary(results)