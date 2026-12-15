"""Strict representative DEM and point-table dialects, synthetic use only."""
import hashlib
import csv
import math
import re
import xml.etree.ElementTree as ET
from bridge.contracts import LabError
from geo.spatial import GRID, point
from geo.plans import Conflict
from references.spatial import SITE


def number(token,limit=5000):
    if not re.fullmatch(r'-?[0-9]{1,6}(?:\.[0-9]{1,24})?(?:[eE][+-]?[0-9]{1,3})?',token):
        raise LabError('Malformed number')
    return point([float(token)],1,limit)[0]


def parse_tile(raw,name):
    # Narrow lexical envelope before XML allocation. No entities or prolog.
    if (not 1<=len(raw)<=16384 or raw.count(b'<')>132 or not raw.isascii()
            or any(x in raw for x in (b'<!',b'<?',b'&',b':',b'\x00'))):
        raise LabError('XML envelope denied')
    try:
        root=ET.fromstring(raw)
    except ET.ParseError as err:
        raise LabError('Malformed tile') from err
    a=root.attrib
    mandatory=dict(tile=name,crs='LAB-EN',vertical='LAB-Z',unit='m',alignment='center',
                   axes='east south',nodata='NA')
    if (root.tag!='SyntheticDEM' or set(a)!=set(mandatory)|{'origin','step','rows','columns','breakBefore'}
            or any(a[k]!=v for k,v in mandatory.items()) or (root.text or '').strip()):
        raise LabError('Tile metadata mismatch')
    for k in ('rows','columns','breakBefore'):
        if not re.fullmatch('[1-9][0-9]?',a[k]):
            raise LabError('Grid metadata')
    r,c,b=map(int,(a['rows'],a['columns'],a['breakBefore']))
    if not (2<=r<=64 and 2<=c<=64 and len(root)==r and b<r):
        raise LabError('Grid dimensions')
    def pair(key):
        return point([number(x) for x in a[key].split()],2)
    x,y=pair('origin')
    dx,dy=pair('step')
    if not (dx>0 and dy>0 and 90<=x<x+dx*(c-1)<=150 and 150<=y-dy*(r-1)<y<=210):
        raise LabError('Grid bounds or spacing')
    values=[]
    for row in root:
        tokens=(row.text or '').split()
        if row.tag!='row' or row.attrib or len(row) or (row.tail or '').strip() or len(tokens)!=c:
            raise LabError('Malformed row')
        values.append([None if t=='NA' else number(t) for t in tokens])
    return (x,y,dx,dy,b),values


class Mosaic:
    def __init__(self,data):
        self.tiles={}
        self.digests={name:hashlib.sha256(data[name+'.xml']).hexdigest() for name in ('west','east')}
        for name in ('west','east'):
            metadata,values=parse_tile(data[name+'.xml'],name)
            if (metadata!=(90 if name=='west' else 120,210,10,10,4)
                    or len(values)!=7 or len(values[0])!=4):
                raise LabError('Tile outside approved profile')
            self.tiles[name]=values
        for left,right in zip(*self.tiles.values(),strict=True):
            if left[-1]!=right[0]:
                raise Conflict([left[-1],right[0]])

    def sample(self,en,method='bilinear',frame=GRID):
        x,y=point(en,2)
        if (frame!=GRID or method not in ('nearest','bilinear') or
                not (90<=x<=150 and 150<=y<=210)):
            raise LabError('Unsupported sample')
        tile='west' if x<=120 else 'east'
        def weights(t):
            if method=='nearest':
                return [(math.floor(t+.5),1.)]
            a=math.floor(t)
            return [(a,1.)] if a==t else [(a,1-(t-a)),(a+1,t-a)]
        cells=[[i,j,u*v] for i,u in weights((210-y)/10)
               for j,v in weights((x-(90 if tile=='west' else 120))/10)]
        values=self.tiles[tile]
        reason='grade break' if {3,4}<={i for i,j,w in cells} else None
        if any(values[i][j] is None for i,j,w in cells):
            reason='nodata'
        origin=90 if tile=='west' else 120
        centers=[[origin+10*j,210-10*i] for i,j,w in cells]
        return dict(centers=centers,source_sha256=self.digests[tile],en=list(en),source=tile+'.xml',vertical='LAB-Z',resolution_m=10,
                    accuracy_m=None,method=method,cells=cells,blocked=reason,
                    status='unresolved' if reason else 'observed' if centers==[[x,y]] else 'derived',
                    height=None if reason else sum(values[i][j]*w for i,j,w in cells))


def points(raw,case,kind):
    if (case not in ('b','c','e') or kind not in ('survey','levels') or
            not 1<=len(raw)<=16384 or not re.fullmatch(rb'[A-Za-z0-9_.,+\r\n-]+',raw)):
        raise LabError('CSV envelope denied')
    rows=csv.reader(raw.decode('ascii').splitlines(),strict=True)
    keys=['id','side','station','branch','feature']
    header=keys+(['lon','lat','ellipsoid_m'] if kind=='survey' else ['LAB-Z_m'])
    if next(rows,None)!=header:
        raise LabError('Unknown fields or coordinate reference')
    selected=[]
    seen={}
    for i,values in enumerate(rows):
        if i>=128 or len(values)!=len(header):
            raise LabError('Point bounds')
        row=dict(zip(keys,values))
        key=row['id']
        if key in seen:
            raise Conflict([seen[key],values])
        seen[key]=values
        if (not re.fullmatch('[bce]-(left|right)-([0-9]{1,3}|extra)',key) or row['side']!=key.split('-')[1]
                or row['branch']!='survey-'+key[0] or row['feature']!='asphalt_edge'):
            raise LabError('Branch, side or feature classification')
        row['station']=number(row['station'],60)
        if kind=='survey':
            p=[number(x) for x in values[5:]]
            east,north,up=SITE.forward(p)
            if abs(up)>1e-7 or not (-10<=east<=50 and -50<=north<=10):
                raise LabError('Survey outside tangent sheet')
            row['en']=[east+100,north+200]
        else:
            row['height']=number(values[5],500)
        if key[0]==case:
            selected.append(row)
    if not selected:
        raise LabError('Empty case')
    return selected
