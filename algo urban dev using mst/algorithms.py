import time
import heapq

class GraphAlgorithms:
    def __init__(self):
        self.reset()

    def reset(self):
        self.steps_log = []

    # --- KRUSKAL'S ALGORITHM (Edge-Centric) ---
    def kruskal(self, vertices, edges):
        # edges = [(u, v, weight), ...]
        self.reset()
        sorted_edges = sorted(edges, key=lambda x: x[2])
        
        parent = {v: v for v in vertices}
        def find(i):
            if parent[i] != i:
                parent[i] = find(parent[i])
            return parent[i]
        
        def union(i, j):
            root_i = find(i)
            root_j = find(j)
            if root_i != root_j:
                parent[root_i] = root_j
                return True
            return False

        mst_edges = []
        total_weight = 0
        
        start_time = time.perf_counter()
        for u, v, w in sorted_edges:
            if union(u, v):
                mst_edges.append((u, v, w))
                total_weight += w
                self.steps_log.append(f"Kruskal picked edge: {u} -- {v} (Cost: {w:.2f})")
        
        exec_time = time.perf_counter() - start_time
        return mst_edges, total_weight, exec_time

    # --- PRIM'S ALGORITHM (Vertex-Centric) ---
    def prim(self, vertices, adj_list):
        self.reset()
        if not vertices: return [], 0, 0
        
        start_node = list(vertices)[0]
        visited = {v: False for v in vertices}
        min_heap = [(0, start_node, None)] # (weight, current_node, from_node)
        
        mst_edges = []
        total_weight = 0
        edges_count = 0
        num_vertices = len(vertices)
        
        start_time = time.perf_counter()
        
        while min_heap and edges_count < num_vertices:
            w, u, parent = heapq.heappop(min_heap)
            
            if visited[u]:
                continue
            
            visited[u] = True
            if parent is not None:
                mst_edges.append((parent, u, w))
                total_weight += w
                self.steps_log.append(f"Prim grew to node: {u} from {parent} (Cost: {w:.2f})")
            
            edges_count += 1
            
            for neighbor, weight in adj_list.get(u, []):
                if not visited[neighbor]:
                    heapq.heappush(min_heap, (weight, neighbor, u))
                    
        exec_time = time.perf_counter() - start_time
        return mst_edges, total_weight, exec_time