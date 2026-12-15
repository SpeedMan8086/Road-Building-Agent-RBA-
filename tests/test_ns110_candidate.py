"""Offline candidate review only. No live loader or deployment changes."""
import hashlib
import json
from pathlib import Path
import unittest
from rba._doctrine_pins import DOCUMENT_PINS
from rba.doctrine import NORTH_STAR_VERSION

BASE=Path(__file__).resolve().parents[1]/'governance/ns110'
RELEASE='620e98b4c3be992822e9b09380ebec3ea9b74e94443e5d04d82e6d993bc146d3'


def verify(raw,documents):
    if hashlib.sha256(raw).hexdigest()!=RELEASE:
        raise ValueError('Untrusted pin set')
    record=json.loads(raw)
    if record['version']!='1.1.0' or set(documents)!=set(dict(DOCUMENT_PINS)):
        raise ValueError('Incorrect version or inventory')
    if record['candidate']!={k:hashlib.sha256(v).hexdigest() for k,v in documents.items()}:
        raise ValueError('Mixed, downgraded or altered release')
    if documents['NORTH_STAR.md'].splitlines()[4]!=b'Version: 1.1.0':
        raise ValueError('Wrong doctrine')


def review_only(operation,target,graph):
    # Synthetic deny model. Only independent visual inspection may pass.
    if operation!='inspect' or target not in graph:
        return False
    seen=set()
    pending=[target]
    while pending:
        key=pending.pop()
        if key in seen:
            continue
        seen.add(key)
        if key not in graph or graph[key][0]!='visual':
            return False
        pending.extend(graph[key][1])
    return True


class CandidateTests(unittest.TestCase):
    def setUp(self):
        self.raw=(BASE/'release.json').read_bytes()
        self.docs={p:(BASE/'candidate'/(p+'.txt')).read_bytes() for p,h in DOCUMENT_PINS}

    def test_versions(self):
        self.assertEqual(NORTH_STAR_VERSION,'1.0.0')
        verify(self.raw,self.docs)
        for p,h in DOCUMENT_PINS:
            self.assertEqual(hashlib.sha256((BASE/'archive'/(p+'.txt')).read_bytes()).hexdigest(),h)
        self.assertEqual(dict(DOCUMENT_PINS),json.loads(self.raw)['original'])

    def test_downgrade_and_substitution(self):
        for path in self.docs:
            for data in (self.docs[path]+b'!',(BASE/'archive'/(path+'.txt')).read_bytes()):
                if data!=self.docs[path]:
                    with self.assertRaises(ValueError):
                        verify(self.raw,{**self.docs,path:data})
        with self.assertRaises(ValueError):
            verify(self.raw.replace(b'1.1.0',b'1.0.0'),self.docs)

    def test_no_physics_authority(self):
        graph={'guard':('physics',[]),'alias':('visual',['shared']),'shared':('visual',['guard']),
               'ambiguous':('unknown',[]),'independent':('visual',[])}
        for op in ('rename','duplicate','create','material','delete','modifier','export','parent','collection'):
            for target in graph:
                self.assertFalse(review_only(op,target,graph))
        for target in ('guard','alias','shared','ambiguous','unknown'):
            self.assertFalse(review_only('inspect',target,graph))
        self.assertTrue(review_only('inspect','independent',graph))
