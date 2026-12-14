"""Independent preimplementation analytic reference; no fitting imports."""
import math


def length(case):return {'a':10+10*math.pi,'b':40.,'c':18*math.pi,'d':10+10*math.pi,'e':30.}[case]


def frame(case,s):
    if case in ('a','d'):
        if s<=10:x,y,h=s,0.,0.
        else:
            t=(s-10)/30;x,y,h=10+30*math.sin(t),30*(1-math.cos(t)),t
    elif case=='b':
        u=s/40;x,y,h=s,8*(3*u*u-2*u*u*u),math.atan2(48*u*(1-u),40)
    elif case=='c':x,y,h=18*math.sin(s/18),18*(1-math.cos(s/18)),s/18
    else:x,y,h=s,0.,0.
    if case=='d':
        theta=math.pi/6;x,y=15+x*math.cos(theta)-y*math.sin(theta),-8+x*math.sin(theta)+y*math.cos(theta);h+=theta
    return (x,y),(-math.sin(h),math.cos(h)),(math.cos(h),math.sin(h))


def reference(case,s,side,edit=None):
    L=length(case);u=s/L
    left,right={'a':(3+.3*u,2.2+.5*u),'b':(3+.3*u,2.5+.5*u),'c':(2.7+.2*u,3.3+.4*u),'d':(3+.3*u,2.2+.5*u),'e':(3+.2*u,2.4+.3*u)}[case]
    bump=0.
    if case=='b':bump=max(0,1-abs(s-12)/2)*.15-max(0,1-abs(s-30)/2)*.12
    z=(2 if case=='d' else 0)+.02*s+bump+(.15*(1-2*u) if side=='left' else -.15*(1-2*u))
    offset=left if side=='left' else -right
    if edit and side=='right':
        offset-=.4
        if edit=='keep_bank':z-=.4/(left+right)*.3*(1-2*u)
    c,n,t=frame(case,s)
    return [c[0]+offset*n[0],c[1]+offset*n[1],z]


def datum(case):
    return {'kind':{'a':'line_arc','b':'s','c':'arc','d':'line_arc','e':'line'}[case],
            'length':length(case),'radius':18. if case=='c' else 30.,'straight':10.,
            'offset':8.,'origin':[15.,-8.] if case=='d' else [0.,0.],
            'heading':math.pi/6 if case=='d' else 0.,'branch':'survey-'+case,'travel':'increasing_s'}
