"""
Graph Implementation with BFS/DFS for Product Recommendations
Shoplink DSA Library
Time Complexity: BFS/DFS O(V + E), Space O(V + E)
"""

class Graph:
    """
    Graph data structure using adjacency list.
    Used for: "customers who bought X also bought Y" recommendations,
              user-product bipartite graph, product relationship graph.
    """
    def __init__(self, directed=False):
        self.adjacency_list = {}
        self.directed = directed
    
    def add_vertex(self, vertex):
        """Add vertex to graph - O(1)"""
        if vertex not in self.adjacency_list:
            self.adjacency_list[vertex] = []
    
    def add_edge(self, v1, v2, weight=None):
        """Add edge between vertices - O(1)"""
        self.add_vertex(v1)
        self.add_vertex(v2)
        
        self.adjacency_list[v1].append((v2, weight))
        
        if not self.directed:
            self.adjacency_list[v2].append((v1, weight))
    
    def get_neighbors(self, vertex):
        """Get all neighbors of vertex - O(degree(v))"""
        return self.adjacency_list.get(vertex, [])
    
    def get_all_vertices(self):
        """Get all vertices - O(V)"""
        return list(self.adjacency_list.keys())
    
    def bfs(self, start, target=None, max_depth=None):
        """
        Breadth-First Search - O(V + E)
        Used for: finding shortest path, level-order traversal
        """
        from collections import deque
        
        visited = set()
        queue = deque([(start, 0)])
        visited.add(start)
        
        while queue:
            vertex, depth = queue.popleft()
            
            if target and vertex == target:
                return vertex
            
            if max_depth and depth >= max_depth:
                continue
            
            for neighbor, _ in self.get_neighbors(vertex):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, depth + 1))
        
        return list(visited) if not target else None
    
    def dfs(self, start, target=None, visited=None):
        """
        Depth-First Search - O(V + E)
        Used for: path finding, cycle detection, topological sort
        """
        if visited is None:
            visited = set()
        
        visited.add(start)
        
        if target and start == target:
            return start
        
        for neighbor, _ in self.get_neighbors(start):
            if neighbor not in visited:
                result = self.dfs(neighbor, target, visited)
                if result:
                    return result
        
        return None
    
    def dfs_iterative(self, start):
        """Iterative DFS to avoid stack overflow - O(V + E)"""
        visited = set()
        stack = [start]
        
        while stack:
            vertex = stack.pop()
            
            if vertex not in visited:
                visited.add(vertex)
                
                for neighbor, _ in self.get_neighbors(vertex):
                    if neighbor not in visited:
                        stack.append(neighbor)
        
        return list(visited)
    
    def find_all_paths(self, start, end, path=None):
        """Find all paths between two vertices - O(V!) worst case"""
        if path is None:
            path = []
        
        path = path + [start]
        
        if start == end:
            return [path]
        
        if start not in self.adjacency_list:
            return []
        
        paths = []
        for neighbor, _ in self.get_neighbors(start):
            if neighbor not in path:
                new_paths = self.find_all_paths(neighbor, end, path)
                paths.extend(new_paths)
        
        return paths
    
    def find_shortest_path(self, start, end):
        """Find shortest path using BFS - O(V + E)"""
        from collections import deque
        
        if start == end:
            return [start]
        
        visited = {start}
        queue = deque([(start, [start])])
        
        while queue:
            vertex, path = queue.popleft()
            
            for neighbor, _ in self.get_neighbors(vertex):
                if neighbor == end:
                    return path + [neighbor]
                
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        return None
    
    def get_connected_components(self):
        """Find all connected components - O(V + E)"""
        visited = set()
        components = []
        
        for vertex in self.get_all_vertices():
            if vertex not in visited:
                component = self.dfs_iterative(vertex)
                components.append(component)
                visited.update(component)
        
        return components
    
    def topological_sort(self):
        """Topological sort for directed acyclic graph - O(V + E)"""
        if not self.directed:
            return None
        
        in_degree = {v: 0 for v in self.get_all_vertices()}
        
        for vertex in self.get_all_vertices():
            for neighbor, _ in self.get_neighbors(vertex):
                in_degree[neighbor] += 1
        
        queue = []
        for vertex, degree in in_degree.items():
            if degree == 0:
                queue.append(vertex)
        
        result = []
        while queue:
            vertex = queue.pop(0)
            result.append(vertex)
            
            for neighbor, _ in self.get_neighbors(vertex):
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        return result if len(result) == len(self.get_all_vertices()) else None


class ProductRecommendationGraph:
    """
    Graph-based product recommendation system.
    Uses bipartite graph: Users <-> Products <-> Products
    Time Complexity: O(V + E) for traversal
    """
    def __init__(self):
        self.product_graph = Graph()
        self.user_product_graph = Graph()
    
    def add_product_relationship(self, product_a, product_b, weight=1):
        """Add relationship between products - O(1)"""
        self.product_graph.add_edge(product_a, product_b, weight)
    
    def record_purchase(self, user_id, product_id):
        """Record user purchase in bipartite graph - O(1)"""
        self.user_product_graph.add_edge(user_id, product_id)
    
    def get_related_products(self, product_id, max_results=5):
        """
        Get related products using BFS - O(V + E)
        Returns: products frequently bought together and 2nd degree recommendations
        """
        # Strengthened DSA: Use actual Breadth-First Search to find deep recommendations
        visited_nodes = self.product_graph.bfs(product_id, max_depth=2)
        
        related = []
        if visited_nodes:
            for node in visited_nodes:
                if node != product_id:
                    # Simulated weight based on depth/connection strength
                    related.append((node, 1))
        
        # Fallback to immediate neighbors if BFS is sparse
        if not related:
            for neighbor, weight in self.product_graph.get_neighbors(product_id):
                related.append((neighbor, weight))
        
        related.sort(key=lambda x: x[1], reverse=True)
        return related[:max_results]
    
    def get_recommendations_for_user(self, user_id, max_results=5):
        """
        Recommend products for user based on similar users - O(V + E)
        Uses collaborative filtering via graph traversal
        """
        user_purchases = set()
        
        for neighbor, _ in self.user_product_graph.get_neighbors(user_id):
            user_purchases.add(neighbor)
        
        recommendations = {}
        
        for purchased in user_purchases:
            for related_product, weight in self.product_graph.get_neighbors(purchased):
                if related_product not in user_purchases:
                    recommendations[related_product] = recommendations.get(related_product, 0) + weight
        
        sorted_recs = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)
        return sorted_recs[:max_results]
    
    def get_also_bought(self, product_id, max_results=5):
        """Get 'customers who bought this also bought' - O(degree(product))"""
        return self.get_related_products(product_id, max_results)