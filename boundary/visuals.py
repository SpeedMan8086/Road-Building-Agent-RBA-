"""SVG overlays and profiles from actual reopened mesh plus independent reference."""
import json,math
from boundary.fixtures.oracle import reference,length
from mutation.storage import write


def evidence_views(root,snapshot,plan):
    obj=next(o for o in snapshot['objects'] if o['name']==plan['target']);v=[r['co'] for r in obj['mesh']['vertices']]
    if plan['append_existing']:v=v[2:]
    record=next(o for o in snapshot['objects'] if o['name']=='Evidence_Record')
    ledger=json.loads(record['custom']['boundary_evidence']);ss=[r['parameter'] for r in ledger['stations']]
    case=plan['case'];L=length(case);refs=[L*i/256 for i in range(257)]
    def chart(filename,title,lines,marks=()):
        points=[p for _,_,ps in lines for p in ps]+[p for _,p in marks]
        lo=[min(p[i] for p in points) for i in (0,1)];hi=[max(p[i] for p in points) for i in (0,1)]
        def pixel(p):return 60+(p[0]-lo[0])*880/max(hi[0]-lo[0],1e-6),550-(p[1]-lo[1])*450/max(hi[1]-lo[1],1e-6)
        svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="600" viewBox="0 0 1000 600">','<rect width="1000" height="600" fill="#14202c"/>',f'<text x="25" y="28" fill="white" font-family="sans-serif">{title}</text>','<text x="25" y="52" fill="white" font-family="sans-serif" font-size="13">Cyan: reopened left; green: reopened right; red dashed: independent reference; amber: provisional / input controls</text>']
        for color,dashed,ps in lines:
            xy=' '.join(f'{x:.3f},{y:.3f}' for x,y in map(pixel,ps));dash=' stroke-dasharray="5 4"' if dashed else ''
            svg.append(f'<polyline points="{xy}" fill="none" stroke="{color}" stroke-width="2"{dash}/>')
        for color,p in marks:
            x,y=pixel(p);svg.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="3" fill="{color}"/>')
        svg.append('</svg>')
        with (root/filename).open('x',encoding='utf-8') as out:out.write('\n'.join(svg))
    lines=[]
    for i,side in enumerate(('left','right')):
        lines.append(('#70ead5' if i==0 else '#a4e36b',False,[p[:2] for p in v[i::2]]))
        lines.append(('#ff7777',True,[reference(case,s,side,plan['edit'])[:2] for s in refs]))
    marks=[('#ffbc55',o['xyz'][:2]) for o in plan['evidence']['observations']]
    chart('boundary_overlay.svg','ENG-006 actual reopened boundaries and independent reference (XY meters)',lines,marks)
    lines=[]
    for i,side in enumerate(('left','right')):
        lines.append(('#70ead5' if i==0 else '#a4e36b',False,[(s,p[2]) for s,p in zip(ss,v[i::2])]))
        lines.append(('#ff7777',True,[(s,reference(case,s,side,plan['edit'])[2]) for s in refs]))
    marks=[('#ffbc55',(s,p[2])) for s,p,row in zip(ss,v[1::2],ledger['stations']) if row['status']=='provisional']
    chart('elevation_profiles.svg','ENG-006 left/right elevation profiles (survey parameter, Z meters)',lines,marks)
    profiles=[]
    for index in sorted({0,len(ss)//2,len(ss)-1}):
        pair=v[2*index:2*index+2];w=math.dist(pair[0][:2],pair[1][:2]);profiles.append(('#70ead5',False,[(-w/2,pair[1][2]),(w/2,pair[0][2])]))
    chart('cross_sections.svg','ENG-006 reopened entry / middle / exit transverse profiles (lateral meters, Z meters)',profiles)
