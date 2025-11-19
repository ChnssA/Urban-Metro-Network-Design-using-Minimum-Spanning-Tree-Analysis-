The Challenge
Problem: Designing new urban metro networks requires massive investment.
Goal: City planners must build a connected, efficient network while minimizing total construction cost.
Risk: Unplanned expansion leads to redundant routes and higher expenditure.
The Project Goal
Model: Frame the metro network design problem as a Minimum Spanning Tree (MST) problem.
Stations are modeled as nodes.
Potential links (existing lines and future tunnels) are weighted edges (cost/distance).
Output: Determine the cost-minimal core network that connects all stations.
Evaluation: Compare the practical efficiency of Prim’s Algorithm vs. Kruskal’s Algorithm based on whether the network model is sparse (initial planning) or dense (full potential links).
![Uploading image.png…]()
