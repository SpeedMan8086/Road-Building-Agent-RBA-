"""Deterministic analysis of stored topology; no width/fidelity inference."""

from collections import Counter
import re


def classify(name):
    patterns = {"visual_road": r".+_VisualRoad_\d+", "physics_road": r"1ROAD_PHYSICSROAD_\d+",
                "gutter": r"1ROAD_Gutter_\d+", "wall": r"1WALL_.+Wall_\d+",
                "terrain": r"1GRASS_.+Terrain_\d+"}
    role = next((role for role, pattern in patterns.items() if re.fullmatch(pattern, name)), "unknown")
    return {"role": role, "basis": "naming_inference", "verified_function": False}


def topology(vertex_count, edges, faces):
    edges = [tuple(sorted(edge)) for edge in edges]
    incidence = Counter(tuple(sorted((a, b))) for face in faces
                        for a, b in zip(face, face[1:] + face[:1]))
    neighbors = {i: set() for i in range(vertex_count)}
    for a, b in edges:
        neighbors[a].add(b)
        neighbors[b].add(a)
    remaining, components = set(neighbors), []
    while remaining:
        pending = [remaining.pop()]
        component = []
        while pending:
            node = pending.pop()
            component.append(node)
            for other in neighbors[node] & remaining:
                remaining.remove(other)
                pending.append(other)
        components.append(sorted(component))
    boundary = sorted(e for e in edges if incidence[e] == 1)
    adjacency = {}
    for a, b in boundary:
        adjacency.setdefault(a, set()).add(b)
        adjacency.setdefault(b, set()).add(a)
    branches = sorted(v for v, linked in adjacency.items() if len(linked) > 2)
    unused, chains = set(boundary), []
    # Split at branches/endpoints, then cover any remaining closed loops.
    starts = sorted(v for v in adjacency if len(adjacency[v]) != 2) + sorted(adjacency)
    for start in starts:
        for other in sorted(adjacency[start]):
            edge = tuple(sorted((start, other)))
            if edge not in unused:
                continue
            chain = [start, other]
            unused.remove(edge)
            while len(adjacency[chain[-1]]) == 2 and chain[-1] != start:
                next_nodes = [v for v in sorted(adjacency[chain[-1]])
                              if tuple(sorted((v, chain[-1]))) in unused]
                if not next_nodes:
                    break
                node = next_nodes[0]
                unused.remove(tuple(sorted((node, chain[-1]))))
                chain.append(node)
            chains.append(chain)
    loose_vertices = sorted(v for v, linked in neighbors.items() if not linked)
    loose_edges = sorted(e for e in edges if incidence[e] == 0)
    nonmanifold = sorted(e for e in edges if incidence[e] > 2)
    return {"components": components, "boundary_pairs": boundary, "boundary_chains": chains,
            "boundary_branches": branches, "loose_vertex_indices": loose_vertices,
            "loose_edge_pairs": loose_edges, "nonmanifold_pairs": nonmanifold,
            "edge_incidence": [[list(e), incidence[e]] for e in edges],
            "boundary_note": "Open boundaries may be intentional; not automatically defects",
            "counts": {"vertices": vertex_count, "edges": len(edges), "faces": len(faces),
                       "boundary_edges": len(boundary), "interior_edges": sum(incidence[e] == 2 for e in edges),
                       "nonmanifold_edges": len(nonmanifold), "loose_vertices": len(loose_vertices),
                       "loose_edges": len(loose_edges), "components": len(components)},
            "face_size_histogram": dict(sorted(Counter(map(len, faces)).items()))}


def bounds(vertices):
    return [[min(v[i] for v in vertices) for i in range(3)],
            [max(v[i] for v in vertices) for i in range(3)]] if vertices else None


def covers_faces(faces, triangles):
    """Check Blender's face-ordered loop triangles against each oriented boundary."""
    if type(triangles) is not list:
        return False
    cursor = 0
    for face in faces:
        corners = set(face)
        if len(face) < 3 or len(corners) != len(face) or any(type(i) is not int for i in face):
            return False
        end = cursor + len(face) - 2
        if end > len(triangles):
            return False
        edges = Counter()
        for tri in triangles[cursor:end]:
            if (type(tri) is not list or len(tri) != 3
                    or any(type(i) is not int or i not in corners for i in tri)
                    or len(set(tri)) != 3):
                return False
            edges.update(zip(tri, tri[1:] + tri[:1]))
        for a, b in zip(face, face[1:] + face[:1]):
            if edges.pop((a, b), 0) != 1 or (b, a) in edges:
                return False
        if any(n != 1 or edges[b, a] != 1 for (a, b), n in edges.items()):
            return False
        cursor = end
    return cursor == len(triangles)
