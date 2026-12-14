"""Wireframe projections of measured reopened geometry, not illustrative art."""

import math
import struct
import zlib

from lab.contracts import workspace_file


def write_wireframes(root, vertices, edges):
    width, height = 1000, 600
    for view in ("top", "perspective"):
        if view == "top":
            points = [(x, -y) for x, y, z in vertices]
        else:
            eye, target = (65, -55, 45), (25, 5, 1.75)
            forward = [b - a for a, b in zip(eye, target)]
            size = math.sqrt(sum(v*v for v in forward))
            forward = [v / size for v in forward]
            right = [forward[1], -forward[0], 0]
            size = math.sqrt(sum(v*v for v in right))
            right = [v / size for v in right]
            up = [right[1]*forward[2], -right[0]*forward[2],
                  right[0]*forward[1] - right[1]*forward[0]]
            points = []
            for vertex in vertices:
                offset = [a - b for a, b in zip(vertex, eye)]
                depth = sum(a*b for a, b in zip(offset, forward))
                if depth <= 0:
                    raise ValueError("Geometry behind evidence camera")
                points.append((sum(a*b for a, b in zip(offset, right))/depth,
                               -sum(a*b for a, b in zip(offset, up))/depth))
        low = [min(p[i] for p in points) for i in range(2)]
        high = [max(p[i] for p in points) for i in range(2)]
        scale = min((width-100)/(high[0]-low[0]), (height-100)/(high[1]-low[1]))
        pixels = [(round((x-(low[0]+high[0])/2)*scale+width/2),
                   round((y-(low[1]+high[1])/2)*scale+height/2)) for x, y in points]
        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
               '<rect width="100%" height="100%" fill="#14202c"/>',
               f'<text x="24" y="28" fill="white" font-family="sans-serif">ENG-002: reopened mesh — {view} wireframe (data projection)</text>']
        raster = bytearray(bytes((20, 32, 44)) * width * height)
        for a, b in edges:
            x0, y0 = pixels[a]
            x1, y1 = pixels[b]
            svg.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="#70ead5" stroke-width="2"/>')
            steps = max(abs(x1-x0), abs(y1-y0), 1)
            for step in range(steps+1):
                x = round(x0+(x1-x0)*step/steps)
                y = round(y0+(y1-y0)*step/steps)
                for dx in (0, 1):
                    for dy in (0, 1):
                        if 0 <= x+dx < width and 0 <= y+dy < height:
                            index = ((y+dy)*width+x+dx)*3
                            raster[index:index+3] = bytes((112, 234, 213))
        svg.append('</svg>')
        with workspace_file(root, f"{view}.svg").open("x", encoding="utf-8") as stream:
            stream.write("\n".join(svg))

        def chunk(name, data):
            return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name+data))

        scanlines = b"".join(b"\0"+raster[y*width*3:(y+1)*width*3] for y in range(height))
        png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">2I5B", width, height, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(scanlines)) + chunk(b"IEND", b""))
        with workspace_file(root, f"{view}.png").open("xb") as stream:
            stream.write(png)
