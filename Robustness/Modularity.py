# Robustness Analysis (Modularity) of Ecological Networks
# =============================================================================
# Study area: Tibetan Plateau
# Description: This script performs robustness analysis on ecological networks by simulating random and malicious attacks on ecological nodes. Random attacks remove nodes randomly, while malicious attacks remove nodes in descending order of degree centrality, in order to evaluate changes in network modularity.
# Dependencies: networkx, geopandas, matplotlib, numpy, python-louvain
# Usage: Set the input file paths in the "User Settings" section below, then run the script.
# =============================================================================

import networkx as nx
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import random
import community as community_louvain  # For community detection and modularity calculation
import matplotlib.ticker as ticker

# =============================================================================
# User Settings — Please modify the paths below before running
# =============================================================================

# Path to the node shapefile (ecological sources)
nodes_file = "your/path/to/nodes.shp"

# Path to the edge shapefile (ecological corridors)
edges_file = "your/path/to/edges.shp"

# Output file path for saving the figure
output_file = "your/path/to/output/figure.tif"

# Number of attack steps
attack_steps = "Number of your attacks"

# Random seed for reproducibility
random_seed = 42 #(The seed value can be set to any integer.)

# =============================================================================
# Initialization
# =============================================================================

random.seed(random_seed)
np.random.seed(random_seed)

# =============================================================================
# Step 1: Load data
# =============================================================================

# Read node and edge shapefiles
nodes_gdf = gpd.read_file(nodes_file)
edges_gdf = gpd.read_file(edges_file)

# Build undirected graph
G = nx.Graph()

# Add nodes (Note: Replace 'id_2' with the actual unique ID field name )
for index, row in nodes_gdf.iterrows():
    G.add_node(row['id_2'], **row)

# Add edges (From_Core = starting node ID column, To_Core = ending node ID column, CW_Dist = edge weight column)
for index, row in edges_gdf.iterrows():
    G.add_edge(row['From_Core'], row['To_Core'], weight=row['CW_Dist'])

# =============================================================================
# Step 1: Define analysis functions
# =============================================================================

# Community detection and modularity calculation
def calculate_modularity(G):
    # Community detection using the Louvain method
    if G.number_of_edges() == 0:
        return None  # No edges present, return None or 0 to indicate undefined modularity
    partition = community_louvain.best_partition(G)
    # Calculate modularity
    modularity = community_louvain.modularity(partition, G)
    return modularity

# Random attacks
def random_failure(G, num_failures):
    G_copy = G.copy()
    nodes = list(G_copy.nodes())
    random.shuffle(nodes)
    for _ in range(num_failures):
        if nodes:
            G_copy.remove_node(nodes.pop())
    return G_copy

# Malicious attack: remove nodes in descending order of degree centrality
def targeted_attack_degree(G, num_attacks):
    G_copy = G.copy()
    for _ in range(num_attacks):
        if G_copy.number_of_nodes() == 0:
            break
        degree_centrality = nx.degree_centrality(G_copy)  # Calculate degree centrality
        max_degree_node = max(degree_centrality, key=degree_centrality.get)  # Find node with highest degree centrality
        G_copy.remove_node(max_degree_node)
    return G_copy

# =============================================================================
# Step 3: Run robustness analysis
# =============================================================================

def main():

    if G.number_of_nodes() <= 0:
        print("Insufficient nodes in the network. Analysis aborted")
        return

    # Print initial modularity
    initial_modularity = calculate_modularity(G)
    print(f"Initial Modularity: {initial_modularity:.4f}")

    # Record modularity after each attack step
    modularity_random = []
    modularity_targeted = []

    for i in range(attack_steps):
        # Random failure
        random_G = random_failure(G, i)
        modularity_random_value = calculate_modularity(random_G)
        modularity_random.append(modularity_random_value if modularity_random_value is not None else 0)

        # Malicious attacks
        targeted_G = targeted_attack_degree(G, i)
        modularity_targeted_value = calculate_modularity(targeted_G)
        modularity_targeted.append(modularity_targeted_value if modularity_targeted_value is not None else 0)

# =============================================================================
# Step 4: Plot results
# =============================================================================

# Set font: Times New Roman
plt.rcParams['font.family'] = 'Times New Roman'

# Plot the chart
fig, ax1 = plt.subplots(figsize=(10, 8))

ax1.tick_params(axis='both', labelsize=30)  # Change the font size of the x-axis and y-axis tick labels
ax1.plot(range(attack_steps), modularity_random, color='blue', alpha=0.5)  # Random attacks
ax1.plot(range(attack_steps), modularity_targeted, color='red', alpha=0.5)  # Malicious attacks
ax1.set_xlabel('Number of nodes removed', fontsize=30)
ax1.set_ylabel('Modularity', fontsize=30)

current_ylim = ax1.get_ylim()
ax1.set_ylim(current_ylim[0], 1.05)
ax1.xaxis.set_major_locator(ticker.MultipleLocator(10))
ax1.legend(loc='upper right', fontsize=20)

fig.tight_layout()

# Save and display figure
plt.savefig(output_file, dpi=300)
plt.show()

# =============================================================================
# Run
# =============================================================================

main()
