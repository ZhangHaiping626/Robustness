# Connectivity Robustness Analysis of Ecological Networks
#==============================================================================
# Study area: Tibetan Plateau
# Description: This script performs connectivity robustness analysis on ecological networks by simulating random failures and malicious attacks. Connectivity robustness is measured as the proportion of nodes in the largest connected component. Threshold values at connectivity > 0.8 and < 0.2 are recorded and annotated on the output figure.
# Dependencies: networkx, geopandas, matplotlib, scipy, numpy
# Usage: Set the input file paths in the "User Settings" section below, then run the script.
# =============================================================================

import networkx as nx
import geopandas as gpd
import matplotlib.pyplot as plt
from scipy.interpolate import make_interp_spline
import matplotlib.ticker as ticker
import random
import numpy as np

# =============================================================================
# User Settings — Please modify the paths and parameters below before running
# =============================================================================

# Path to the node shapefile
nodes_file = "your/path/to/nodes.shp"

# Path to the edge shapefile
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
    G.add_node(row['id_2'], pos=(row.geometry.x, row.geometry.y))

# Add edges (From_Core = starting node ID column, To_Core = ending node ID column, CW_Dist = edge weight column)
for index, row in edges_gdf.iterrows():
    G.add_edge(row['From_Core'], row['To_Core'], weight=row['CW_Dist'])

# =============================================================================
# Step 1: Define analysis functions
# =============================================================================

# Calculate connectivity robustness as the proportion of nodes in the largest connected component relative to the total number of nodes. A value above 0.8 indicates high connectivity; below 0.2 indicates collapse. Returns 0 if the network has 2 or fewer nodes.
def network_connectivity(G):
    if G.number_of_nodes() <= 2:
        return 0
    largest_cc = max(nx.connected_components(G), key=len)
    return len(largest_cc) / G.number_of_nodes()

# Random attacks
def random_failure(G, num_failures):
    G_copy = G.copy()
    nodes = list(G_copy.nodes())
    random.shuffle(nodes)
    for _ in range(min(num_failures, G_copy.number_of_nodes())):
        if nodes:
            G_copy.remove_node(nodes.pop())
    return G_copy

# Malicious attack: remove nodes in descending order of degree centrality
def targeted_attack_degree(G, num_attacks):
    G_copy = G.copy()
    for _ in range(min(num_attacks, G_copy.number_of_nodes())):
        if G_copy.number_of_nodes() == 0:
            break
        degree_centrality = nx.degree_centrality(G_copy)  # Calculate degree centrality
        max_degree_node = max(degree_centrality, key=degree_centrality.get)  # Find node with highest degree centrality
        G_copy.remove_node(max_degree_node)
    return G_copy

# Apply moving average smoothing to the data
def moving_average(data, window_size=10):
    return np.convolve(data, np.ones(window_size)/window_size, mode='valid')

# =============================================================================
# Step 3: Run robustness analysis
# =============================================================================

def main():

    if G.number_of_nodes() <= 0:
        print("Insufficient nodes in the network. Analysis aborted")
        return

        # Record connectivity values
        connectivity_random = []
        connectivity_targeted = []

        # Record the number of attacks when connectivity first drops below 0.8 and 0.2
        random_above_08 = None
        random_below_02 = None
        targeted_above_08 = None
        targeted_below_02 = None

        for i in range(attack_steps):

        # Random failure
        random_G = random_failure(G, i)
        connectivity_random_value = network_connectivity(random_G)
        connectivity_random.append(connectivity_random_value)

        # Malicious attacks
        targeted_G = targeted_attack_degree(G, i)
        connectivity_targeted_value = network_connectivity(targeted_G)
        connectivity_targeted.append(connectivity_targeted_value)

        # Record threshold crossing points
        if connectivity_random_value < 0.8 and random_above_08 is None:
            random_above_08 = i
        if connectivity_random_value < 0.2 and random_below_02 is None:
            random_below_02 = i

        if connectivity_targeted_value < 0.8 and targeted_above_08 is None:
            targeted_above_08 = i
        if connectivity_targeted_value < 0.2 and targeted_below_02 is None:
            targeted_below_02 = i

    # Print threshold values
    print(f"Random Failure  - Connectivity first drops below 0.8 at attack step: {random_above_08}")
    print(f"Random Failure  - Connectivity first drops below 0.2 at attack step: {random_below_02}")
    print(f"Targeted Attack - Connectivity first drops below 0.8 at attack step: {targeted_above_08}")
    print(f"Targeted Attack - Connectivity first drops below 0.2 at attack step: {targeted_below_02}")

# ==========================================================================
# Step 4: Smooth curves and plot results
# ==========================================================================

    #Apply moving average smoothing
    connectivity_random_smoothed = moving_average(connectivity_random, window_size=1)
    connectivity_targeted_smoothed = moving_average(connectivity_targeted, window_size=1)

    # Interpolate for smooth curves
    attack_steps_smooth = np.linspace(0, attack_steps - 1, 1000)
    connectivity_random_smooth = make_interp_spline(range(len(connectivity_random_smoothed)), connectivity_random_smoothed, k=2)(attack_steps_smooth)
    connectivity_targeted_smooth = make_interp_spline(range(len(connectivity_targeted_smoothed)), connectivity_targeted_smoothed, k=3)(attack_steps_smooth)

    # Set font
    plt.rcParams['font.family'] = 'Times New Roman'

    # Plot
    offset = -0.098
    fig, ax1 = plt.subplots(figsize=(10, 8))
    ax1.tick_params(axis='both', labelsize=30)

    # Blue: random failure / Red: targeted attack
    ax1.plot(attack_steps_smooth, connectivity_random_smooth,  color='blue', alpha=0.5)
    ax1.plot(attack_steps_smooth, connectivity_targeted_smooth,  color='red', alpha=0.5)

    # Annotate threshold points
    if random_above_08 is not None:
        ax1.scatter(random_above_08, connectivity_random[random_above_08], marker='o', edgecolor='blue', alpha=0.5, facecolor='none', s=100)
        ax1.text(random_above_08 -5, connectivity_random[random_above_08] - 0.08, f'{random_above_08}', color='blue', alpha=0.5, fontsize=30)

    if random_below_02 is not None:
        ax1.scatter(random_below_02, connectivity_random[random_below_02], marker='o', edgecolor='blue', alpha=0.5, facecolor='none', s=100)
        ax1.text(random_below_02 - 5, connectivity_random[random_below_02]- 0.08, f'{random_below_02}', color='blue', alpha=0.5, fontsize=30)

    if targeted_above_08 is not None:
        ax1.scatter(targeted_above_08, connectivity_targeted[targeted_above_08], marker='o', edgecolor='red', alpha=0.5, facecolor='none', s=100)
        ax1.text(targeted_above_08 -5, connectivity_targeted[targeted_above_08] - 0.08, f'{targeted_above_08}', color='red', alpha=0.5, fontsize=30)

    if targeted_below_02 is not None:
        ax1.scatter(targeted_below_02, connectivity_targeted[targeted_below_02], marker='o', edgecolor='red', alpha=0.5, facecolor='none', s=100)
        ax1.text(targeted_below_02- 5, connectivity_targeted[targeted_below_02] - 0.08, f'{targeted_below_02}', color='red', alpha=0.5, fontsize=30)

    # Axis labels and layout
    ax1.set_xlabel('Number of nodes removed', fontsize=30)
    ax1.set_ylabel('Connectivity robustness', fontsize=30)
    ax1.set_ylim(bottom=-0.1 + offset)
    ax1.set_xticks(range(0, attack_steps, 10))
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
