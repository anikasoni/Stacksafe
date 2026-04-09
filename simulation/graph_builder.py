# simulation/graph_builder.py
import networkx as nx

def build_graph(assembly: dict) -> nx.DiGraph:
    """
    Build directed assembly graph.
    Nodes: part IDs with tolerance attributes
    Edges: joint IDs with spec_limit attribute
    """
    G = nx.DiGraph()

    for pid, part in assembly["parts"].items():
        G.add_node(pid,
                   name=part["name"],
                   nominal_mm=part["nominal_mm"],
                   tolerance_mm=part["tolerance_mm"])

    for jid, joint in assembly["joints"].items():
        spec = joint.get("spec_limit_mm", assembly["global_spec"])
        G.add_edge(joint["from"], joint["to"],
                   joint_id=jid,
                   spec_limit_mm=spec)

    return G

def get_tolerance_chains(G: nx.DiGraph) -> list[list]:
    """
    Return all simple paths in the graph (= tolerance chains).
    Each path is a list of node IDs.
    """
    nodes = list(G.nodes)
    chains = []
    for src in nodes:
        for dst in nodes:
            if src != dst:
                paths = list(nx.all_simple_paths(G, src, dst))
                chains.extend(paths)

    seen = set()
    unique = []
    for c in chains:
        key = tuple(c)
        if key not in seen:
            seen.add(key)
            unique.append(c)
    return unique