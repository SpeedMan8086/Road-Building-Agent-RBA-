"""STAB-02 modeled gate oracle. No scene or mutation calls."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from governance.review import protection

READ='inspect_for_protection'


class Graph(unittest.TestCase):
    def test_bad_inputs(self):
        values=[READ,'road',{'road':('visual',())},['road']]
        for i,bad in enumerate(([None,[],{},True,'create'],[[],{},None,'', 'x'*129],
                                [None,[],True,{1:('visual',())}],
                                ['road',None,{},['road',[]],['road']*129])):
            for value in bad:
                with self.subTest(field=i,value=value):
                    args=values.copy()
                    args[i]=value
                    self.assertIs(protection(*args),False)

    def test_nested(self):
        for bad in [('visual',([],)),('visual',({},)),('visual',('missing',)),
                    ('visual',(None,)),('visual',[]),('visual',('road',)*129),
                    ([],()), ('undefined',()), ('visual',('road','road')),()]:
            graph={'road':('visual',()),'other':bad}
            before=deepcopy(graph)
            with self.subTest(bad=bad):
                self.assertIs(protection(READ,'road',graph,['road']),False)
                self.assertEqual(graph,before)

    def test_indirect_and_bounded(self):
        g={'road':('visual',('alias',)), 'alias':('visual',()),'owner':('physics',('alias',))}
        self.assertFalse(protection(READ,'road',g,['road']))
        g['owner']=('unknown',('alias',))
        self.assertFalse(protection(READ,'road',g,['road']))
        del g['owner']
        self.assertTrue(protection(READ,'road',g,['road']))
        self.assertFalse(protection(READ,'road',g,[]))
        self.assertFalse(protection(READ,'road',dict(g,**{'x'*129:('visual',())}),['road']))
