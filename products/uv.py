"""Directional visual UV loops shared without importing Blender or profiling dependencies."""
import math


def directional(v,regions):
    rows=[]
    start=0
    for i,mat in enumerate(regions):
        if i and mat!=regions[i-1]:start=0
        a,b,c,d=v[2*i:2*i+4]
        mid=lambda x,y: [(p+q)*.5 for p,q in zip(x,y)]
        span=lambda x,y: math.dist(x[:2],y[:2])/2 if mat==1 else 1
        end=start+math.dist(mid(a,b),mid(c,d))/(4,2,3)[mat]
        rows.extend([(0,start),(span(a,b),start),(span(c,d),end),(0,end)])
        start=end
    return rows
