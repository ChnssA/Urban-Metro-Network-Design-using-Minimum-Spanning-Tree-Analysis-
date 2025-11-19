import matplotlib.pyplot as plt
import networkx as nx
import math
import random

# IMPORT FROM OTHER FILES
from metro_data import HYDERABAD_STATIONS
from algorithms import GraphAlgorithms

class NetworkApp:
    def __init__(self):
        self.vertices = set()
        self.edges = [] # (u, v, w)
        self.adj_list = {}
        self.node_positions = {} 
        self.node_colors = {}
        self.algo = GraphAlgorithms()

    def add_vertex(self, name, pos=None, color='gray'):
        self.vertices.add(name)
        if pos:
            self.node_positions[name] = pos
        self.node_colors[name] = color

    def add_edge(self, u, v, w):
        if u not in self.vertices: self.add_vertex(u)
        if v not in self.vertices: self.add_vertex(v)

        self.edges.append((u, v, w))
        
        if u not in self.adj_list: self.adj_list[u] = []
        if v not in self.adj_list: self.adj_list[v] = []
        
        self.adj_list[u].append((v, w))
        self.adj_list[v].append((u, w))

    def calculate_distance(self, coord1, coord2):
        # Euclidean approximation for visualization (lat/lon to ~km)
        dx = (coord1[0] - coord2[0]) * 111 
        dy = (coord1[1] - coord2[1]) * 111
        return math.sqrt(dx**2 + dy**2)

    def load_demo_data(self):
        print("\nLoading Real-World Hyderabad Metro Data...")
        
        # 1. Add Vertices and Colors from Data File
        for name, data in HYDERABAD_STATIONS.items():
            # Map line names to hex colors
            c_map = {"Red": "#ff4d4d", "Blue": "#4d4dff", "Green": "#2ecc71", "Purple": "#9b59b6"}
            self.add_vertex(name, pos=data["pos"], color=c_map.get(data["line"], "gray"))

        # 2. Create Edges (Simulate Urban Planning)
        # In a planning scenario, we calculate costs between ALL nearby nodes
        station_names = list(HYDERABAD_STATIONS.keys())
        print("  > Calculating potential tunnel costs between stations...")
        
        for i in range(len(station_names)):
            for j in range(i + 1, len(station_names)):
                u = station_names[i]
                v = station_names[j]
                
                dist = self.calculate_distance(HYDERABAD_STATIONS[u]["pos"], HYDERABAD_STATIONS[v]["pos"])
                
                # Threshold: Only consider connecting stations within 3.5km
                if dist < 3.5: 
                    self.add_edge(u, v, dist)

    def get_user_input(self):
        print("\n--- INPUT MODE ---")
        print("Enter edges in format: Node1, Node2, Distance")
        print("Example: Mysore Road, Majestic, 2.5")
        print("Type 'done' when finished.")
        
        while True:
            entry = input("> ")
            if entry.lower() == 'done':
                break
            try:
                if ',' in entry:
                    parts = entry.split(',')
                else:
                    parts = entry.split()
                
                # Strip whitespace from parts
                parts = [p.strip() for p in parts]

                if len(parts) != 3:
                    print("Error: Please enter exactly 3 values separated by commas.")
                    continue
                
                u, v = parts[0], parts[1]
                w = float(parts[2])
                self.add_edge(u, v, w)
            except ValueError:
                print("Error: Distance must be a number.")

    def visualize_process(self):
        if not self.vertices:
            print("No graph data found!")
            return

        # --- 1. RUN ALGORITHMS ---
        print("\n--- 1. CALCULATING MST STRATEGIES ---")
        
        mst_k, cost_k, time_k = self.algo.kruskal(self.vertices, self.edges)
        print(f"\n[Kruskal's Strategy] (Global Min Sort)")
        for i, log in enumerate(self.algo.steps_log):
            if i < 5: print(f"  {log}")
        if len(self.algo.steps_log) > 5: print(f"  ... and {len(self.algo.steps_log)-5} more steps")
        print(f"  >> Total Cost: {cost_k:.2f} | Time: {time_k:.6f}s")

        mst_p, cost_p, time_p = self.algo.prim(self.vertices, self.adj_list)
        print(f"\n[Prim's Strategy] (Local Greedy Growth)")
        print(f"  >> Total Cost: {cost_p:.2f} | Time: {time_p:.6f}s")

        # --- 2. VISUALIZATION PLOTS ---
        has_coords = len(self.node_positions) == len(self.vertices) and len(self.vertices) > 0
        
        G = nx.Graph()
        for u, v, w in self.edges:
            G.add_edge(u, v, weight=w)
        
        if has_coords:
            pos = {n: (self.node_positions[n][1], self.node_positions[n][0]) for n in self.vertices}
            print("\n[Visualizer] Using Geographical Coordinates.")
        else:
            pos = nx.spring_layout(G, seed=42)
            print("\n[Visualizer] Using Abstract Layout (No Coordinates).")

        fig = plt.figure(figsize=(16, 9))
        
        # Subplot 1
        ax1 = plt.subplot(2, 2, 1)
        ax1.set_title("Output 1: Full Graph (Candidate Tunnels)", fontsize=12, fontweight='bold')
        node_c = [self.node_colors.get(n, 'lightgray') for n in G.nodes()]
        nx.draw_networkx_nodes(G, pos, node_size=150, node_color=node_c, ax=ax1)
        nx.draw_networkx_edges(G, pos, edge_color='gray', style='dashed', alpha=0.3, ax=ax1)
        
        if len(G.nodes) > 20:
            key_stations = ["Miyapur", "LB Nagar", "Nagole", "Raidurg", "MGBS", "Ameerpet"]
            labels = {n: n for n in G.nodes() if n in key_stations or "Interchange" in str(self.node_colors.get(n))}
        else:
            labels = {n: n for n in G.nodes()}
        nx.draw_networkx_labels(G, pos, labels, font_size=8, font_weight='bold', ax=ax1)
        
        if not has_coords:
            edge_labels = {(u, v): f"{d['weight']:.1f}" for u, v, d in G.edges(data=True)}
            nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7, ax=ax1)

        # Subplot 2
        ax2 = plt.subplot(2, 2, 2)
        ax2.set_title(f"Output 2: Optimized Network (MST) Cost: {cost_k:.2f}", fontsize=12, fontweight='bold', color='green')
        nx.draw_networkx_edges(G, pos, edge_color='lightgray', style=':', alpha=0.3, ax=ax2)
        mst_G = nx.Graph()
        mst_G.add_edges_from([(u, v) for u, v, w in mst_k])
        nx.draw_networkx_nodes(G, pos, node_size=150, node_color=node_c, ax=ax2)
        nx.draw_networkx_edges(mst_G, pos, edge_color='green', width=2.5, ax=ax2)
        nx.draw_networkx_labels(G, pos, labels, font_size=8, font_weight='bold', ax=ax2)
        
        # Subplot 3
        ax3 = plt.subplot(2, 1, 2)
        self.plot_complexity_analysis(ax3)

        plt.tight_layout()
        plt.show()

    def plot_complexity_analysis(self, ax):
        ax.set_title("Output 3: Time Complexity Analysis", fontsize=12, fontweight='bold')
        sizes = [10, 50, 100, 200, 300, 400, 500]
        t_prim = []
        t_kruskal = []

        for n in sizes:
            temp_verts = range(n)
            temp_edges = []
            temp_adj = {i: [] for i in temp_verts}
            for i in range(n):
                if i < n-1:
                    w = random.randint(1, 100)
                    temp_edges.append((i, i+1, w))
                    temp_adj[i].append((i+1, w))
                    temp_adj[i+1].append((i, w))
                if i < n-2:
                    target = random.randint(i+2, n-1)
                    w = random.randint(1, 100)
                    temp_edges.append((i, target, w))
                    temp_adj[i].append((target, w))
                    temp_adj[target].append((i, w))

            _, _, tk = self.algo.kruskal(temp_verts, temp_edges)
            t_kruskal.append(tk)
            _, _, tp = self.algo.prim(temp_verts, temp_adj)
            t_prim.append(tp)

        ax.plot(sizes, t_prim, 'o-', label="Prim's", color='blue')
        ax.plot(sizes, t_kruskal, 's-', label="Kruskal's", color='orange')
        ax.set_xlabel("Number of Stations")
        ax.set_ylabel("Time (s)")
        ax.legend()
        ax.grid(True, linestyle='--', alpha=0.6)

if __name__ == "__main__":
    app = NetworkApp()
    print("========================================")
    print("   URBAN METRO NETWORK OPTIMIZER")
    print("========================================")
    print("1. Load Hyderabad Demo Data (Accurate Coords)")
    print("2. Enter Custom Graph Data")
    
    choice = input("\nSelect Option (1/2): ")
    
    if choice == '1':
        app.load_demo_data()
    else:
        app.get_user_input()

    app.visualize_process()