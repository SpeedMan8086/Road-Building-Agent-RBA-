"""Fixed site catalogue. No reference-derived authority."""
from dataclasses import asdict
from mutation.contracts import revision
from geo.plans import CASES,scope,fuse,dependencies as brackets
from references.intake import LAB
from references.spatial import SITE
from references.adapters import Mosaic,points


def admitted_package(case):
    data,audit=LAB.batch(case)
    Mosaic(data)
    pkg=fuse(case,points(data['survey.csv'],case,'survey'),points(data['levels.csv'],case,'levels'),case=='e')
    p=pkg.provenance
    p['manifests']={k:asdict(v) for k,v in LAB.sources.items()}
    p['registration'].update(tangent=asdict(SITE),sheet_translation=[100,200],up='survey plane only')
    p.update(schema=2,grants=[asdict(LAB.acquisition),asdict(LAB.processing)],
             sources={'survey':'survey.csv','levels':'levels.csv'},raw_point_tables={
                 k:v.decode('ascii') for k,v in data.items() if k.endswith('.csv')})
    p["admission_sha256"]=revision(audit["scope"])
    return pkg,audit


def package(case):
    return admitted_package(case)[0]


def admitted_plan(name):
    pkg,audit=admitted_package(CASES[name])
    return dict(pkg.plan(),oracle='ENG-009-r1',rights=pkg.provenance['grants'],
                admission_sha256=pkg.provenance['admission_sha256']),audit


def plan(name):
    return admitted_plan(name)[0]


def catalogue():
    return {name:plan(name) for name in CASES}


def dependencies(rows,p):
    """Trace the interval endpoints and every potential PCHIP slope input."""
    result=brackets(rows,p['hypothesis'])
    e=p['evidence']
    previous=[]
    for row,entry in zip(rows,result,strict=True):
        s=row['parameter']
        links={'XY':[],'Z':[]}
        for side in ('left','right'):
            for component,index in [('XY',0),('Z',2)]:
                obs=[o for o in e['observations'] if o['side']==side and o['xyz'][index] is not None]
                i=max(i for i,o in enumerate(obs) if o['station']<=s)
                if obs[i]['station']==s:
                    support=[obs[i]]
                elif (e['method']=='linear' or obs[i]['sharp'] or obs[i+1]['sharp']
                      or (side=='right' and component=='Z' and row['status']=='provisional')):
                    support=obs[i:i+2]
                else:
                    support=obs[max(0,i-1):i+3]
                links[component].extend(o['id']+':'+component for o in support)
        both=links['XY']+links['Z']
        for name,record in entry['properties'].items():
            record['support']=list(dict.fromkeys(links['XY'] if name=='width' else
                                                  previous+both if name=='grade' else both))
        previous=both
    return result
