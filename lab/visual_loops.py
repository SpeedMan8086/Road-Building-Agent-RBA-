"""ENG-007 offline visual-only oracle for already qualified, locked sections.

Checks stored material and loop evidence, including the split 004 seam.
Source survey, Blender operator identity and persistence require separate proof.
"""
import math
from bridge.contracts import LabError

MATERIALS = ("RoadWhiteLines", "RoadNoLines", "RoadWhiteLinesCracked")
REGIONS = ((0, 0), (1, 1), (0,)*8 + (1,)*8 + (2,)*9, (0, 1), (0,), (1,))
NAMES = tuple(f"LAB_VisualRoad_{i:03}" for i in range(1, 7))


def require(value):
    if not value:
        raise LabError("Invalid visual material or UV evidence")


def vector(row, width):
    return (type(row) is list and len(row) == width
            and all(type(x) in (int, float) and math.isfinite(x) for x in row))


def _check(mesh, locked, regions):
    require(type(mesh) is dict)
    vertices = mesh["v"]
    count = len(regions)
    for points in (vertices, locked):
        require(type(points) is list and len(points) == 2*(count+1)
                and all(vector(point, 3) for point in points))
    require(vertices == locked)
    faces = mesh["f"]
    require(type(faces) is list and len(faces) == count)
    slots = list(dict.fromkeys(regions))
    require(mesh["slots"] == [MATERIALS[i] for i in slots])
    indices = mesh["indices"]
    require(type(indices) is list and all(type(i) is int for i in indices)
            and indices == [slots.index(i) for i in regions])
    require(type(mesh["uv"]) is dict and set(mesh["uv"]) == {"RoadUV"})
    loops = mesh["uv"]["RoadUV"]
    require(type(loops) is list and len(loops) == count*4
            and all(vector(pair, 2) for pair in loops))
    maximum = 0.0
    for j, material in enumerate(regions):
        k = 2*j
        face = faces[j]
        require(type(face) is list and all(type(i) is int for i in face)
                and face == [k, k+1, k+3, k+2])
        a, b, c, d = vertices[k:k+4]
        if not j or material != regions[j-1]:
            start = 0.0
        length = math.hypot(*(c[i]+d[i]-a[i]-b[i] for i in range(3))) / 2
        end = start + length / (4, 2, 3)[material]
        left, right = math.dist(a[:2], b[:2]), math.dist(c[:2], d[:2])
        require(all(math.isfinite(n) and n > 0 for n in (left, right, length, end)))
        w, z = (left/2, right/2) if material == 1 else (1, 1)
        actual = loops[j*4:j*4+4]
        if j and material == regions[j-1]:
            # Shared right and left corners must agree directly across the edge.
            for previous, current in zip((4*j-2, 4*j-1), (1, 0)):
                gap = math.dist(loops[previous], actual[current])
                require(gap < 1e-5)
                maximum = max(maximum, gap)
        target = [(0, start), (w, start), (z, end), (0, end)]
        for index, point in enumerate(actual):
            error = math.dist(point, target[index])
            require(error < 1e-5)
            maximum = max(maximum, error)
            x, y = actual[index-1]
            u, v = actual[(index+1) % 4]
            cross = (point[0]-x)*(v-point[1]) - (point[1]-y)*(u-point[0])
            require(math.isfinite(cross) and cross > 0)
        start = end
    return maximum


def check(roads, locked):
    """Caller supplies independently authenticated original vertex arrays."""
    try:
        for table in (roads, locked):
            require(type(table) is dict and set(table) == set(NAMES))
        require(locked[NAMES[0]] == [[x, y, 0] for x in (0, 4, 8) for y in (3, -3)])
        require(locked[NAMES[1]] == [[x, y, 2] for y in (20, 23, 26) for x in (8, 12)])
        require(locked[NAMES[3]] == [[x, y, z] for x, z in ((0, 0), (4, 0), (9, .5))
                                     for y in (3, -3)])
        result = {name: _check(roads[name], locked[name], regions)
                  for name, regions in zip(NAMES, REGIONS)}
        for name, offset in zip(NAMES[4:], (0, 2)):
            require(locked[name] == locked[NAMES[3]][offset:offset+4])
            require(roads[name]["uv"]["RoadUV"] ==
                    roads[NAMES[3]]["uv"]["RoadUV"][2*offset:2*offset+4])
        return result
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        raise LabError("Malformed visual evidence") from exc
