"""Precommitted independent analytic equations; never imports construction tools."""
import math


def reference(kind, length, radius, angle, offset, u):
    if kind == 'line': return (length*u, 0.0, 0.0)
    if kind == 'arc':
        a=abs(angle)*u;s=1 if angle>0 else -1
        return (radius*math.sin(a),s*radius*(1-math.cos(a)),angle*u)
    if kind == 's':
        return (length*u,offset*(3*u*u-2*u*u*u),math.atan2(6*offset*u*(1-u),length))
    raise ValueError('Unknown analytic reference')


def arc_length(kind,length,radius,angle,offset,u=1.0):
    if kind=='line':return length*u
    if kind=='arc':return radius*abs(angle)*u
    n=1024;step=u/n
    def speed(t):return math.sqrt(length*length+(6*offset*t*(1-t))**2)
    return step/3*(speed(0)+speed(u)+sum((4 if i%2 else 2)*speed(i*step) for i in range(1,n)))


def hermite_reference(x0,x1,y0,y1,d0,d1,x):
    t=(x-x0)/(x1-x0)
    return (2*t**3-3*t*t+1)*y0+(t**3-2*t*t+t)*(x1-x0)*d0+(-2*t**3+3*t*t)*y1+(t**3-t*t)*(x1-x0)*d1

# For knots(0,2,9), Y(0,3,0): clipped endpoint d0=27/14, interior0,
# right endpoint secant formula clips to 3*(-3/7)=-9/7. PCHIP endpoint convention.
HORIZONTAL_CUBIC_AT_5=hermite_reference(2,9,3,0,0,-9/7,5)
# Z(0,1,2): d0=73/126; weighted harmonic interior with w1=16,w2=11.
VERTICAL_INTERIOR=(16+11)/(16/(1/2)+11/(1/7))
VERTICAL_CUBIC_AT_5=hermite_reference(2,9,1,2,VERTICAL_INTERIOR,0,5)
