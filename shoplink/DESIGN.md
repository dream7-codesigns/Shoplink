# Shoplink E-Commerce System - Design Documentation
## Chapter 23: Five-Step System Design Process

---

## 1. USE CASES GENERATION

### Actors
1. **Customer** - Shoppers who browse, search, and purchase products
2. **Admin** - System administrators who manage products and monitor operations
3. **System** - Automated processes for recommendations, trending, and order handling

### Scenarios

#### Browse Products
- Actor: Customer
- Flow: Home -> View Products -> Filter by Category -> Sort by Price/Rating -> View Product Details
- Success: Display product catalog with filtering and sorting capabilities

#### Search Products
- Actor: Customer
- Flow: Search Input -> Autocomplete Suggestions -> Select Product -> View Details
- Success: Search returns relevant products within 100ms
- DSA Used: Trie, Hash Table

#### Add to Cart
- Actor: Customer
- Flow: View Product -> Click "Add to Cart" -> Cart Updated -> Continue Shopping
- Success: Product added to cart and quantity updated
- DSA Used: Stack for action history and undo support

#### Checkout Process
- Actor: Customer
- Flow: Cart Review -> Click Checkout -> Order Created -> Payment Processing -> Order Confirmation
- Success: Order placed, inventory updated, and confirmation returned
- DSA Used: Queue for order processing pipeline

#### View Recommendations
- Actor: Customer
- Flow: View Product -> See Related Products -> Click Recommendation -> View Product
- Success: Display relevant related products
- DSA Used: Graph with BFS

#### Track Order
- Actor: Customer
- Flow: Order History -> View Order Details -> Track Status
- Success: Display order status and history
- DSA Used: Hash Table for order lookup

---

## 2. CONSTRAINTS AND ANALYSIS

### Scale
- **Products**: 100 to 10,000 products in catalog
- **Concurrent Users**: Up to 10 simultaneous users
- **Transactions**: Up to 100 orders per day for demo/project scope

### Performance Requirements
| Operation | Target Latency | Acceptable |
|-----------|----------------|------------|
| Product Search | < 100ms | Yes |
| Add to Cart | < 50ms | Yes |
| Checkout | < 500ms | Yes |
| Recommendations | < 200ms | Yes |
| Trending Display | < 100ms | Yes |

### Resource Constraints
- **Memory**: 512MB application limit
- **CPU**: 2 core server allocation
- **Network**: API rate limit 100 req/sec for image service

### Data Growth
- Product catalog: +10 to +100 products/day
- User base: small academic/demo user growth
- Order volume: low daily order growth within single-node limits

---

## 3. BASIC DESIGN

### Architecture Overview
```text
[Frontend: HTML/CSS/JS] -> [Flask API] -> [DSA Modules]
                                      -> [In-Memory Data Store]
```

### Component Responsibilities

#### Frontend Layer
- HTML/CSS for product display, cart UI, and responsive design
- JavaScript for API calls, DOM updates, and interactions

#### Backend Layer
- Flask routes for pages and APIs
- Session management
- Request validation and error handling

#### DSA Module Layer
| Data Structure | Purpose | File |
|---------------|---------|------|
| HashTable | User sessions, product lookup, order storage | `hash_table.py` |
| Stack | Action history, browse history, undo | `stack.py` |
| Queue | Order processing pipeline, payment queue | `queue.py` |
| MaxHeap | Trending products, top-k by views/sales | `heap.py` |
| Graph | Product recommendations, user-product relations | `graph.py` |
| Merge/Quick Sort | Product catalog sorting | `sort.py` |
| Trie | Search autocomplete | `search.py` |

### External Integrations
- Image service for product assets
- No formal database required for the assignment scope

---

## 4. BOTTLENECKS

### Hash Table Issues
- Problem: Collision handling can degrade performance
- Impact: O(n) lookup in the worst case
- Mitigation: Chaining plus resizing at load factor threshold

### Graph Traversal Slowdown
- Problem: Dense graphs increase BFS cost
- Impact: O(V + E) becomes expensive as edges grow
- Mitigation: Limit traversal depth and prune weak connections

### Heap Memory with Large Top-K
- Problem: Large heaps use more memory than needed
- Impact: Higher space usage for trending calculations
- Mitigation: Cap heap size to a fixed k

### Queue Backlog During Traffic Spikes
- Problem: Order processing can back up
- Impact: Delayed checkout completion
- Mitigation: Priority tiers for urgent orders

### Search Performance
- Problem: Trie memory grows with vocabulary size
- Impact: Larger in-memory footprint
- Mitigation: Index only meaningful terms and keep scope bounded

---

## 5. SCALABILITY

### Iterative Improvements
| Component | Current | Improvement | Expected Gain |
|-----------|---------|-------------|---------------|
| Hash Function | Polynomial | Faster hash implementation | 20% faster |
| Graph Adjacency | Full list | Weight-based pruning | 50% fewer edges |
| Heap Size | Unbounded | Cap at k=10 | 90% memory reduction |
| Queue Processing | Single-threaded | Async workers | 5x throughput |
| Cache Hot Products | None | LRU cache | Better repeat access |

### Horizontal Scaling Strategy
1. Add more stateless API instances if needed
2. Use Redis for distributed session storage
3. Partition large datasets by user or product range
4. Use CDN delivery for images

### Monitoring and Alerts
- Queue depth > 1000 -> Alert
- Search latency > 200ms -> Alert
- Hash table load factor > 0.9 -> Resize trigger
- Memory > 400MB -> Eviction or cleanup

---

## COMPLEXITY ANALYSIS SUMMARY

| Operation | Data Structure | Best | Average | Worst | Space |
|-----------|---------------|------|---------|-------|-------|
| Insert | HashTable | O(1) | O(1) | O(n) | O(n) |
| Search | HashTable | O(1) | O(1) | O(n) | O(n) |
| Push/Pop | Stack | O(1) | O(1) | O(1) | O(n) |
| Enqueue/Dequeue | Queue | O(1) | O(1) | O(1) | O(n) |
| Insert/Extract | Heap | O(log n) | O(log n) | O(log n) | O(n) |
| Traverse | Graph | O(V + E) | O(V + E) | O(V + E) | O(V + E) |
| Sort | MergeSort | O(n log n) | O(n log n) | O(n log n) | O(n) |
| Sort | QuickSort | O(n log n) | O(n log n) | O(n^2) | O(log n) |
| Search | Binary | O(log n) | O(log n) | O(log n) | O(1) |
| Prefix Search | Trie | O(m) | O(m) | O(m) | O(alphabet * m * n) |

---

## PROJECT STRUCTURE

```text
SHOPLINK/
|-- shoplink/
|   |-- dsalib/
|   |-- templates/
|   |-- static/
|   |-- app.py
|   `-- data/
|-- DESIGN.md
`-- README.md
```

---

## RUNNING THE APPLICATION

```bash
cd shoplink
pip install -r requirements.txt
python app.py
```

Open `http://localhost:5000`

## DSA FEATURES DEMONSTRATED
1. Hash Table for user/product/order lookup
2. Stack for action history and undo
3. Queue for order processing
4. Heap for trending products
5. Graph for related-product recommendations
6. Sorting for catalog ordering
7. Trie for autocomplete and prefix search
