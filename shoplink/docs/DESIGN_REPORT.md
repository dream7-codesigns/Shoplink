# Shoplink Enterprise E-Commerce System
## Design Documentation - Chapter 23 Five-Step Methodology

---

## 1. USE CASES GENERATION

### 1.1 Actor Definitions

| Actor | Description | Responsibilities |
|-------|-------------|------------------|
| Customer | End shoppers | Browse, search, add to cart, checkout, track orders |
| Guest | Unauthenticated users | Browse catalog and search |
| Seller | Product vendors | Manage inventory and view analytics |
| Admin | System administrators | User management and monitoring |
| Delivery Agent | Logistics partners | Update delivery status and routes |
| System | Automated processes | Payments, notifications, and reports |

### 1.2 Priority Matrix

| Use Case | Actor | Priority | DSA Structures Used |
|----------|-------|----------|-------------------|
| UC-001: Product Search | Customer | Critical | Trie, Heap, Hash Table |
| UC-002: Add to Cart | Customer | High | Stack, Hash Table |
| UC-003: Checkout | Customer | Critical | Queue, Priority Queue, Graph |
| UC-004: Flash Sale | Customer | Critical | Heap, Queue |
| UC-005: Recommendations | Customer | High | Graph, Heap |
| UC-006: Order Tracking | Customer | Medium | Queue, Stack |
| UC-007: Admin Analytics | Admin | High | Heap, AVL Tree |
| UC-008: Price Range Query | Customer | Medium | AVL Tree |
| UC-009: Delivery Routing | Delivery Agent | Medium | Graph |
| UC-010: VIP Processing | Customer | High | Priority Queue |

### 1.3 Detailed Scenarios

**UC-001: Product Search Flow**
```text
1. User types "wireless" -> Trie autocomplete suggests "wireless headphones"
2. Trie prefix search returns matching product IDs in O(m)
3. Results are ranked by Heap popularity score
4. User clicks product -> Record in Hash Table session
5. Add to cart -> Stack records the action for undo support
```

**UC-002: Flash Sale Flow**
```text
1. Flash sale starts at scheduled time
2. Up to 10 concurrent users attempt purchase during peak demo activity
3. Priority Queue processes by VIP tier (Platinum -> Gold -> Silver -> Bronze -> Regular)
4. Heap tracks inventory in real time
5. Graph recommends alternatives when items sell out
6. Queue buffers order processing to prevent overload
```

---

## 2. CONSTRAINTS AND ANALYSIS

### 2.1 Scale Constraints

| Metric | Value | Challenge |
|--------|-------|-----------|
| Products | 100-10,000 | Search latency and indexing |
| Concurrent Users | Up to 10 | Single-node peak traffic |
| Orders/Hour | Up to 10 | Demo checkout pipeline |
| Uptime | Best effort for project demo | System reliability |
| Search Latency | <100ms (P95) | Algorithm efficiency |
| Checkout Latency | <500ms | Pipeline optimization |
| Memory Limit | 512MB | Data structure overhead |

### 2.2 Resource Constraints

| Resource | Constraint | Mitigation |
|----------|-----------|------------|
| Image API | 100 req/sec | Caching and lazy loading |
| Database | None (assignment) | Custom in-memory structures |
| Server | Single deployment | Keep scope monolithic and lightweight |

### 2.3 Algorithmic Complexity Requirements

- Hash Table operations: O(1) average, O(n) worst case
- AVL Tree operations: O(log n)
- Graph traversal: O(V + E)
- Sorting: O(n log n)
- Memory overhead: less than 2x data size where practical

---

## 3. BASIC DESIGN

### 3.1 Architecture Diagram

```text
[Frontend: HTML/CSS/JS]
    -> [Flask API Server]
    -> [DSA Layer]
    -> [In-Memory Data Store]

DSA Layer includes:
- Hash Table
- Stack
- Queue / Priority Queue
- Heap
- AVL Tree
- Graph
- Trie / Radix Trie
- Sorting
- Fuzzy Search
```

### 3.2 DSA Implementation Mapping

| Data Structure | File | Class | Use Case |
|---------------|------|-------|----------|
| Hash Table | `hash_table.py` | `HashTable` | Sessions, products, orders |
| Stack | `stack.py` | `Stack`, `ActionHistory` | Cart undo, browse history |
| Queue | `queue.py` | `Queue`, `OrderProcessingQueue` | Order pipeline |
| Priority Queue | `queue.py` | `PriorityQueue` | VIP processing |
| MaxHeap | `heap.py` | `MaxHeap`, `TrendingProducts` | Trending products |
| MinHeap | `heap.py` | `MinHeap` | Ordered processing helpers |
| AVL Tree | `avl_tree.py` | `AVLTree` | Price range queries |
| Graph | `graph.py` | `Graph`, `ProductRecommendationGraph` | Recommendations and routes |
| Trie | `search.py` | `Trie` | Autocomplete |
| Radix Trie | `enterprise_search.py` | `RadixTrie` | Compressed prefix search |
| Merge Sort | `sort.py` | `merge_sort` | Stable sorting |
| Quick Sort | `sort.py` | `quick_sort` | In-memory sorting |
| Fuzzy Search | `advanced_search.py` | `fuzzy_search` | Typo tolerance |

### 3.3 External Image System

| Type | Source | Fallback 1 | Fallback 2 |
|------|--------|------------|------------|
| Product Photos | Local assets | Picsum | Placehold.co |
| Category Icons | Font Awesome | Placehold.co | Text labels |
| User Avatars | Image URLs | UI Avatars | Initials |
| Banners | Local images | Picsum | CSS gradient |

---

## 4. BOTTLENECKS ANALYSIS

### 4.1 Identified Bottlenecks

| Bottleneck | Impact | Severity | Mitigation |
|------------|--------|----------|------------|
| Hash Collisions | O(n) lookup worst case | High | Dynamic resizing |
| Dense Graph Connections | O(V + E) slowdown | Medium | Prune weak edges |
| Large Heap Operations | Memory bloat | Medium | Cap heap at fixed k |
| Traffic Spike | Queue backlog | Critical | Priority tiers and buffering |
| Trie Memory | Larger vocabulary footprint | Low | Radix compression |
| AVL Rebalancing | Rotation overhead | Low | Keep tree balanced and scoped |

### 4.2 Performance Degradation Scenarios

```text
Scenario 1: Many users search the same prefix
- Impact: Hot trie branch
- Mitigation: Prefix caching and memoization

Scenario 2: Peak concurrent checkout activity
- Impact: Order queue backlog
- Mitigation: VIP priority queue and buffering

Scenario 3: Large price range query
- Impact: More traversal work
- Mitigation: Cached results and pagination
```

---

## 5. SCALABILITY PLAN

### 5.1 Iteration 1: Immediate Improvements

| Component | Current | Improvement | Expected Gain |
|-----------|---------|-------------|---------------|
| Hash Function | Polynomial | Better hash implementation | 30% faster |
| Graph Storage | Adjacency List | Compressed sparse storage | Lower memory use |
| Heap Size | Unbounded | Cap at k=100 | Major memory reduction |
| Queue Processing | Single-threaded | Async workers | Higher throughput |

### 5.2 Iteration 2: Horizontal Scaling

| Component | Strategy | Complexity |
|-----------|----------|------------|
| Session Storage | Redis cluster | O(1) distributed |
| Product Search | External search index | O(log n)-style retrieval |
| Order Queue | Message broker | Persistent queueing |
| Image CDN | Cloud storage/CDN | Global edge delivery |

### 5.3 Iteration 3: Advanced Optimization

| Component | Approach | Target |
|-----------|----------|--------|
| Recommendation Graph | Smarter ranking models | Better personalization |
| Price Index | Faster update path | Real-time updates |
| User Behavior | Event history | Richer analytics |
| Delivery Routes | Better pathfinding | Improved logistics |

---

## 6. COMPLEXITY ANALYSIS REFERENCE

### 6.1 Time Complexity Summary

| Operation | Data Structure | Best | Average | Worst | Space |
|-----------|---------------|------|---------|-------|-------|
| Insert | Hash Table | O(1) | O(1) | O(n) | O(n) |
| Search | Hash Table | O(1) | O(1) | O(n) | O(n) |
| Push/Pop | Stack | O(1) | O(1) | O(1) | O(n) |
| Enqueue/Dequeue | Queue | O(1) | O(1) | O(1) | O(n) |
| Insert/Extract | Heap | O(log n) | O(log n) | O(log n) | O(n) |
| Traverse | Graph BFS/DFS | O(V + E) | O(V + E) | O(V + E) | O(V + E) |
| Sort | Merge Sort | O(n log n) | O(n log n) | O(n log n) | O(n) |
| Sort | Quick Sort | O(n log n) | O(n log n) | O(n^2) | O(log n) |
| Search | Binary | O(log n) | O(log n) | O(log n) | O(1) |
| Prefix Search | Trie | O(m) | O(m) | O(m) | O(alphabet x m x n) |
| Insert/Delete | AVL Tree | O(log n) | O(log n) | O(log n) | O(n) |
| Range Query | AVL Tree | O(log n) | O(log n + k) | O(log n + k) | O(n) |
| Fuzzy Match | Levenshtein | O(m x n) | O(m x n) | O(m x n) | O(min(m,n)) |

### 6.2 Space Complexity Summary

| Structure | Space | Notes |
|-----------|-------|-------|
| Hash Table | O(n + m) | n items, m buckets |
| Stack | O(n) | Maximum depth |
| Queue | O(n) | Fixed capacity |
| Binary Heap | O(n) | Complete tree |
| AVL Tree | O(n) | Balanced |
| Graph | O(V + E) | Vertices plus edges |
| Trie | O(alphabet x total_chars) | Better with compression |

---

## 7. PROJECT STRUCTURE

```text
shoplink/
|-- app.py
|-- dsalib/
|   |-- __init__.py
|   |-- hash_table.py
|   |-- stack.py
|   |-- queue.py
|   |-- heap.py
|   |-- graph.py
|   |-- avl_tree.py
|   |-- sort.py
|   |-- search.py
|   |-- enterprise_search.py
|   |-- advanced_search.py
|   |-- flash_sale.py
|   `-- cart_system.py
|-- templates/
|   `-- index.html
|-- static/
|   |-- css/
|   |   `-- style.css
|   |-- js/
|   |   `-- app.js
|   `-- images/
|       `-- logo.png
|-- docs/
|   `-- DESIGN_REPORT.md
|-- DESIGN.md
`-- README.md
```

---

## 8. DSA VERIFICATION CHECKLIST

### Mandatory Requirements
- [x] Hash Table with collision handling
- [x] Stack for undo/history
- [x] Queue for order processing
- [x] Heap/Priority Queue for trending/priority logic
- [x] Graph with BFS/DFS
- [x] Sorting with O(n log n)
- [x] Binary search capability

### Documentation
- [x] Use cases with actors
- [x] Constraints analysis
- [x] Basic design architecture
- [x] Bottlenecks identification
- [x] Scalability iterations
- [x] Complexity analysis

---

Generated for Chapter 23: Five-Step System Design Process
