# Shoplink: DSA-Powered E-Commerce Platform

## 1. Problem Statement
Modern e-commerce platforms struggle with slow product lookup, inefficient order handling, and weak recommendation flows when built on naive linear operations. Shoplink solves this by using custom Data Structures and Algorithms to keep the most important commerce operations near `O(1)` or `O(log n)` wherever possible.

This project is designed as a lightweight academic/demo e-commerce system that demonstrates how DSA choices improve performance in search, cart handling, checkout, recommendations, trending, and price filtering.

## 2. Project Scope and Source of Truth
This README is the source of truth for project scope and scale.

- Deployment model: Single-node monolithic application
- Backend: Flask application in `app.py`
- Frontend: HTML, CSS, and JavaScript templates
- Storage model: In-memory custom data structures for core logic
- Project type: DSA-focused academic/demo e-commerce platform

## 3. Defined Users and Traffic Limits
The required user scale is now explicitly defined for the project:

- Total supported user base: `1-100 users`
- Peak concurrent users: `up to 10 users at the same time`
- Target throughput: `up to 20 requests per second` on a single deployment
- Target checkout throughput: `up to 3 checkout/payment requests per second`
- Target search throughput: `up to 10 search/autocomplete requests per second`

These figures match the lightweight single-server design of the project and avoid over-claiming enterprise-scale capacity that is not required for this implementation.

## 4. Actors and Use Cases

### Actors
- Customer
- Admin
- System

### Core Use Cases
- Search products with autocomplete
- Browse products by category
- Add products to cart
- Undo cart actions
- Checkout and process payments
- View related product recommendations
- Track trending products
- Filter products by price
- Process priority orders

## 5. Features
- **Priority-Driven Checkout**: Express or higher-priority orders are handled with queue-based priority logic.
- **Cart Operations with Undo**: Stack-based action history supports undo behavior.
- **Intelligent Recommendations**: BFS traversal on a recommendation graph suggests related products.
- **High-Speed Searching**: Trie and AVL-based indexing support autocomplete and efficient range lookup.
- **Trending Products**: Heap-based tracking keeps popular products readily available.
- **Price Indexing**: AVL tree maintains balanced product price access.
- **Payment Flow Support**: Checkout/payment flow is integrated into the app structure.

## 6. Data Structures Used, Purpose, and Complexity
- **Hash Table (Chaining)**: User sessions, product lookup, order lookup. `O(1)` average
- **Stack**: Cart undo and action history. `O(1)`
- **Queue**: Order processing and asynchronous workflow handling. `O(1)`
- **Priority Queue / Heap**: Priority checkout and trending products. `O(log n)`
- **Graph (Adjacency List + BFS)**: Product recommendations and related-item traversal. `O(V + E)`
- **AVL Tree**: Price indexing and range queries. `O(log n)`
- **Trie**: Prefix search and autocomplete. `O(m)`
- **Sorting Algorithms**: Product ordering with `O(n log n)` behavior

## 7. Five-Step System Design Compliance

### Step 1: Use Cases Generation
- Customer searches, browses, carts, checks out, and receives recommendations
- Admin monitors operations and manages data
- System processes trending logic, recommendations, and queued work

### Step 2: Constraints and Analysis
- User scale is explicitly defined as `1-100 total users`
- Peak concurrency is explicitly defined as `<=10 concurrent users`
- Throughput is explicitly defined as `<=20 req/sec`
- Product catalog may contain hundreds to thousands of products
- Design stays monolithic because distributed infrastructure is unnecessary for the required scale

### Step 3: Basic Design
- Frontend templates render the customer interface
- Flask routes serve pages and APIs
- `dsalib/` holds the custom DSA implementations used by the application
- In-memory structures act as the main operational data layer

### Step 4: Bottlenecks
- Linear search over products is too slow at scale
- Naive order processing delays high-priority checkouts
- Recommendation lookup becomes expensive without graph traversal limits
- Sorting large product lists repeatedly can be inefficient without `O(n log n)` methods

### Step 5: Scalability Improvements
- Keep hot data in memory for low-latency access
- Use a single-node deployment for this demo scope
- Prefer algorithmic efficiency over infrastructure complexity
- Leave horizontal scaling as a future improvement, not a current project claim

## 8. Rules and Requirement Coverage

### Mandatory DSA Requirements
- [x] Hash table used
- [x] Stack used
- [x] Queue used
- [x] Heap or priority queue used
- [x] Graph traversal used
- [x] Balanced or efficient search structure used
- [x] `O(n log n)` sorting demonstrated
- [x] Complexity justification documented

### Project Documentation Requirements
- [x] Problem statement defined
- [x] Users/actors defined
- [x] Use cases defined
- [x] Constraints defined
- [x] User scale defined
- [x] Requests-per-second target defined
- [x] Architecture defined
- [x] Bottlenecks identified
- [x] Scalability approach defined
- [x] Run instructions provided

## 9. Performance Targets
These are the intended targets for the current project scope:

| Operation | Target |
|-----------|--------|
| Product search | `< 100ms` |
| Add to cart | `< 50ms` |
| Checkout | `< 500ms` |
| Recommendations | `< 200ms` |
| Trending lookup | `< 100ms` |

These are design targets for the demo application. They are not a claim of full production benchmarking under enterprise load.

## 10. How to Run
1. Ensure Python `3.9+` is installed.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the benchmark:

```bash
python benchmark.py
```

4. Start the Flask app:

```bash
python app.py
```

5. Open:

```text
http://localhost:5000
```

## 11. Deploying The Whole App
This repository currently runs as two services:

- Flask storefront in `app.py`
- Node.js Daraja payment service in `server.js`

To deploy the whole app, use Render with the included root [`render.yaml`](e:\SHOPLINK APP\render.yaml):

1. Push the repo to GitHub.
2. In Render, create a new Blueprint from the repo.
3. Let Render create both `shoplink-web` and `shoplink-payments`.
4. Set the `shoplink-payments` Daraja environment variables in the Render dashboard.
5. Set `DARAJA_CALLBACK_URL` on `shoplink-payments` to:
   `https://<your-shoplink-web-domain>/api/payment/callback`
6. Redeploy `shoplink-payments`.

The Flask app now proxies `/api/payment/*` to the private payment service, so users only need the public `shoplink-web` URL.

Notes:

- The payment service currently stores transaction data on its local filesystem, so payment history resets on redeploy unless you later move that data to persistent storage.
- If you reuse this repo with Windows-based deployment tooling, remove any stray root file named `nul`.

## 12. Sample Benchmark Output
```text
1. Hash Table vs Naive List Search (N=5000)
   => Hash Table Time (O(1)): 0.0002s
   => Naive List Time (O(N)): 0.0226s
   => Speedup: 93.10x faster

2. Priority Queue (Min-Heap) Operations (N=5000)
   => Insert items (O(N log N) total): 0.0138s

3. Quick Sort Performance
   => Sorting items (O(N log N)): 0.0272s

4. AVL Tree vs Naive List Insert/Search (N=5000)
   => AVL Insert Time (O(N log N) total): 0.1383s
```

## 13. Important Scope Note
Earlier project documents in this repository contain larger and conflicting scale numbers. For submission and final definition, use the scope in this README:

- `1-100 total users`
- `<=10 concurrent users`
- `<=20 requests per second`

This keeps the documentation aligned with the actual monolithic demo implementation.
