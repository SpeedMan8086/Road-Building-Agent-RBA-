"""Synthetic, decoded DEM5A cell model only. No XML, file, CRS transform or live grant."""
from dataclasses import dataclass
import math
import re

from bridge.contracts import LabError


@dataclass(frozen=True)
class _Grid:
    bounds: tuple
    offset: int
    samples: tuple

    def cell(self, x, y):
        """Return latitude,longitude in 0.1 arcseconds and optional synthetic metres."""
        if type(x) is not int or type(y) is not int or not (0 <= x < 225 and 0 <= y < 150):
            raise LabError("Out of bounds")
        _, west, north, _ = self.bounds
        index = 225*y+x-self.offset
        height = self.samples[index] if 0 <= index < len(self.samples) else None
        return (north-2*y-1, west+2*x+1), height


def _integers(row, n):
    return type(row) is tuple and len(row) == n and all(type(x) is int for x in row)


def decode(record):
    """Apply GSI 5.3 grid semantics to normalized test records, with a fictitious height frame."""
    fixed = dict(crs="JGD2024", axes="B,L", vertical="SYNTHETIC-HEIGHT",
                 low=(0,0), high=(224,149), step=(2,2), alignment="center", order="+x -y")
    if (type(record) is not dict or set(record) != fixed.keys() | {"bounds","start","values"}
            or any(record[k] != v for k,v in fixed.items())
            or not all(_integers(record[k],2) for k in ("low","high","step","start"))
            or not _integers(record["bounds"],4)):
        raise LabError("Unexpected profile")
    s,w,n,e = record["bounds"]
    if not (-3240000 <= s < n <= 3240000 and -6480000 <= w < e <= 6480000
            and n-s == 300 and e-w == 450 and s % 300 == 0 and w % 450 == 0):
        raise LabError("Wrong angular extent")
    x,y = record["start"]
    rows = record["values"]
    offset = y*225+x
    if (not (0 <= x < 225 and 0 <= y < 150) or type(rows) is not list
            or not 1 <= len(rows) <= 33750-offset):
        raise LabError("Invalid start or count")
    samples = []
    for row in rows:
        if type(row) is not tuple or len(row) != 2 or not all(type(t) is str for t in row):
            raise LabError("Invalid cell")
        label, value = row
        if label == "データなし" and value == "-9999.":
            samples.append(None)
        elif (label == "地表面" and re.fullmatch(r"-?[0-9]{1,4}(?:\.[0-9]{1,2})?", value)
              and float(value) != -9999):
            samples.append(float(value))
        else:
            raise LabError("Unsupported sample or contradictory nodata")
    return _Grid(record["bounds"], offset, tuple(samples))


def seam(left, right, row):
    """Adjacent centers have distinct positions. No duplicate edge sample or extrapolation."""
    if type(left) is not _Grid or type(right) is not _Grid:
        raise LabError("Unknown grid")
    (lat1,lon1), a = left.cell(224,row)
    (lat2,lon2), b = right.cell(0,row)
    if lat1 != lat2 or lon2-lon1 != 2 or a is None or b is None:
        raise LabError("Missing or misregistered seam")
    return a,b


def assess_controls(anchors, checks, xy_limit, z_limit):
    """Synthetic post-registration residual audit. Never fit a transform to held-out data."""
    def number(x):
        return type(x) in (int,float) and -1e6 < x < 1e6
    if (type(anchors) is not list or not 3 <= len(anchors) <= 128
            or type(checks) is not list or not 2 <= len(checks) <= 128
            or not all(number(x) and x > 0 for x in (xy_limit,z_limit))):
        raise LabError("Control count or tolerance")
    ids, sites = set(), set()
    for rows, size in ((anchors,3),(checks,6)):
        for row in rows:
            if (type(row) is not tuple or len(row) != size or type(row[0]) is not str
                    or not re.fullmatch("[A-Za-z0-9_-]{1,64}", row[0])
                    or not all(number(x) for x in row[1:])
                    or row[0] in ids or row[1:3] in sites):
                raise LabError("Invalid or reused control")
            ids.add(row[0])
            sites.add(row[1:3])
    _,x,y = anchors[0]
    _,u,v = anchors[1]
    if not any((u-x)*(b-y) != (v-y)*(a-x) for _,a,b in anchors[2:]):
        raise LabError("Collinear anchors")
    xy = [math.hypot(row[3],row[4]) for row in checks]
    z = [abs(row[5]) for row in checks]
    if max(xy) > xy_limit or max(z) > z_limit:
        raise LabError("Residual exceeds fixture tolerance")
    return dict(max_xy=max(xy), max_z=max(z),
                rmse_xy=math.sqrt(math.fsum(x*x for x in xy)/len(xy)),
                rmse_z=math.sqrt(math.fsum(x*x for x in z)/len(z)))
