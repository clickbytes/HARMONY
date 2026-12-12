import copy
import unittest
from pathlib import Path
from graph_plan import load_json, validate_graph, validate_state, ready, ancestors

class GraphTests(unittest.TestCase):
    def setUp(self):
        self.g=load_json(Path(__file__).resolve().parent.parent/'research'/'graph-plan.json')
    def test_baseline(self):
        ts,order=validate_graph(self.g)
        self.assertEqual(len(ts),84)
        self.assertEqual(ready(ts,order,{}),['G00.01'])
        self.assertIn('G06.05',ancestors('G13.02',ts,order))
        self.assertFalse(any(ts[x]['scope']=='partner' for x in ancestors('G13.02',ts,order)))
    def test_cycle(self):
        self.g['tasks'][0]['depends_on']=['G00.02']
        with self.assertRaisesRegex(ValueError,'cycle'): validate_graph(self.g)
    def test_missing_dependency(self):
        self.g['tasks'][0]['depends_on']=['NOPE']
        with self.assertRaisesRegex(ValueError,'unknown dependency'): validate_graph(self.g)
    def test_duplicate(self):
        self.g['tasks'].append(copy.deepcopy(self.g['tasks'][0]))
        with self.assertRaisesRegex(ValueError,'duplicate task'): validate_graph(self.g)
    def test_gerg(self):
        self.g['tasks'][0]['owner']='GERG'
        with self.assertRaisesRegex(ValueError,'forbidden owner'): validate_graph(self.g)
    def test_partner_permission(self):
        self.g['tasks'][-2]['external_authorization_required']=False
        with self.assertRaisesRegex(ValueError,'authority'): validate_graph(self.g)
    def test_core_optional_dependency(self):
        self.g['tasks'][0]['depends_on']=['G14.01']
        with self.assertRaisesRegex(ValueError,'optional branch'): validate_graph(self.g)
    def test_missing_acceptance_evidence(self):
        ts,_=validate_graph(self.g)
        s={'format':'harmony.task-state/1-proposal','graph_revision':self.g['revision'],'tasks':{'G00.01':{'status':'accepted'}}}
        with self.assertRaisesRegex(ValueError,'disposition'): validate_state(s,self.g,ts)
    def test_missing_prerequisite_disposition(self):
        ts,_=validate_graph(self.g)
        s={'format':'harmony.task-state/1-proposal','graph_revision':self.g['revision'],'tasks':{'G00.02':{'status':'accepted','outcome':'engineering_only','review_ref':'example','reviewer':'example','reviewed_revision':'example','evidence_refs':['example']}}}
        with self.assertRaisesRegex(ValueError,'unresolved dependency'): validate_state(s,self.g,ts)
    def test_valid_record_unlocks_local_tasks(self):
        ts,o=validate_graph(self.g)
        # Synthetic record for tool test only; never scientific evidence.
        s={'format':'harmony.task-state/1-proposal','graph_revision':self.g['revision'],'tasks':{'G00.01':{'status':'accepted','outcome':'engineering_only','review_ref':'fixture:review','reviewer':'fixture:reviewer','reviewed_revision':'fixture:rev','evidence_refs':['fixture:evidence']}}}
        st=validate_state(s,self.g,ts)
        self.assertEqual(set(ready(ts,o,st)),{'G00.02','G00.03','G01.01'})

if __name__=='__main__': unittest.main()
