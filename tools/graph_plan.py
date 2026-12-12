#!/usr/bin/env python3
"""Read-only helper for the proposed HARMONY task DAG; not an agent executor."""
import argparse
import collections
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
STATUSES = {'planned', 'in_progress', 'blocked', 'accepted', 'rejected', 'deferred'}
OUTCOMES = {'engineering_only', 'supported', 'bounded_negative', 'inconclusive'}
SCOPES = {'core', 'extension', 'partner'}


def load_json(path):
    def strict(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                raise ValueError(f'duplicate JSON key: {k}')
            d[k] = v
        return d
    with Path(path).open(encoding='utf-8') as f:
        return json.load(f, object_pairs_hook=strict,
                         parse_constant=lambda x: (_ for _ in ()).throw(ValueError(f'nonfinite JSON value: {x}')))


def validate_graph(g):
    if g.get('format') != 'harmony.graph-plan/1-proposal':
        raise ValueError('unsupported graph format')
    if not isinstance(g.get('revision'), str) or not g['revision']:
        raise ValueError('missing revision')
    p = [x['id'] for x in g['phases']]
    if len(set(p)) != len(p):
        raise ValueError('duplicate phase')
    ts = {}
    readonly = set(g['read_only_repositories'])
    if 'GERG' not in readonly:
        raise ValueError('GERG must be reference-only')
    for t in g['tasks']:
        i = t['id']
        if i in ts:
            raise ValueError(f'duplicate task: {i}')
        if t['phase'] not in p or not i.startswith(t['phase'] + '.'):
            raise ValueError(f'invalid phase: {i}')
        if t['scope'] not in SCOPES or t['status'] != 'planned':
            raise ValueError(f'invalid task scope or baseline status: {i}')
        if t['owner'].casefold() in {r.casefold() for r in readonly}:
            raise ValueError(f'forbidden owner: {i}')
        if t['owner'] != 'HARMONY' and (not t['external_authorization_required'] or t['scope'] != 'partner'):
            raise ValueError(f'upstream task lacks conditional authority: {i}')
        for field in ('title','owner','action','acceptance','stop_rule'):
            if not isinstance(t[field], str) or not t[field].strip():
                raise ValueError(f'empty {field}: {i}')
        if not t['outputs'] or any(not isinstance(x,str) or not x.strip() for x in t['outputs']):
            raise ValueError(f'empty outputs: {i}')
        ds=t['depends_on']
        if len(set(ds)) != len(ds):
            raise ValueError(f'duplicate dependency: {i}')
        ts[i] = t
    for i, t in ts.items():
        for d in t['depends_on']:
            if d not in ts:
                raise ValueError(f'unknown dependency: {i} -> {d}')
            if t['scope'] == 'core' and ts[d]['scope'] != 'core':
                raise ValueError(f'core task depends on optional branch: {i} -> {d}')
    indeg={i:len(t['depends_on']) for i,t in ts.items()}
    children=collections.defaultdict(list)
    for i,t in ts.items():
        for d in t['depends_on']:
            children[d].append(i)
    q=collections.deque(sorted(i for i,v in indeg.items() if not v))
    order=[]
    while q:
        i=q.popleft(); order.append(i)
        for c in sorted(children[i]):
            indeg[c]-=1
            if not indeg[c]: q.append(c)
    if len(order)!=len(ts):
        raise ValueError('task dependency cycle')
    return ts,order


def validate_state(state, g, ts):
    if state.get('format')!='harmony.task-state/1-proposal' or state.get('graph_revision')!=g['revision']:
        raise ValueError('state format or graph revision mismatch')
    s=state['tasks']
    if not isinstance(s,dict):
        raise ValueError('state tasks must be an object')
    for i,r in s.items():
        if i not in ts or r.get('status') not in STATUSES:
            raise ValueError(f'unknown task or status in state: {i}')
        if r['status']=='accepted':
            if r.get('outcome') not in OUTCOMES:
                raise ValueError(f'accepted task without disposition: {i}')
            for k in ('review_ref','reviewer','reviewed_revision'):
                if not isinstance(r.get(k),str) or not r[k].strip():
                    raise ValueError(f'accepted task missing {k}: {i}')
            refs=r.get('evidence_refs')
            if not isinstance(refs,list) or not refs or any(not isinstance(x,str) or not x.strip() for x in refs):
                raise ValueError(f'accepted task missing evidence_refs: {i}')
            if ts[i]['external_authorization_required'] and not (isinstance(r.get('authority_ref'),str) and r['authority_ref'].strip()):
                raise ValueError(f'accepted external task lacks recorded authority reference: {i}')
            for d in ts[i]['depends_on']:
                if s.get(d,{}).get('status')!='accepted':
                    raise ValueError(f'accepted task has unresolved dependency: {i} -> {d}')
    return s


def ready(ts, order, s):
    return [i for i in order if s.get(i,{}).get('status','planned')=='planned'
            and all(s.get(d,{}).get('status')=='accepted' for d in ts[i]['depends_on'])]


def ancestors(i,ts,order):
    if i not in ts: raise ValueError(f'unknown task {i}')
    found=set(); stack=list(ts[i]['depends_on'])
    while stack:
        d=stack.pop()
        if d not in found:
            found.add(d); stack.extend(ts[d]['depends_on'])
    return [d for d in order if d in found]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--graph',type=Path,default=ROOT.parent/'research'/'graph-plan.json')
    p.add_argument('--state',type=Path,help='optional reviewed disposition snapshot (no writes)')
    act=p.add_mutually_exclusive_group(required=True)
    act.add_argument('--validate',action='store_true')
    act.add_argument('--ready',action='store_true')
    act.add_argument('--packet',metavar='TASK_ID')
    act.add_argument('--ancestors',metavar='TASK_ID')
    act.add_argument('--summary',action='store_true')
    act.add_argument('--mermaid',action='store_true')
    a=p.parse_args()
    try:
        g=load_json(a.graph); ts,order=validate_graph(g)
        s=validate_state(load_json(a.state),g,ts) if a.state else {}
        r=set(ready(ts,order,s))
        if a.validate:
            print(f'Valid task DAG: {len(ts)} nodes, {sum(len(t["depends_on"]) for t in ts.values())} edges. Evidence and authority NOT independently verified.')
        elif a.ready:
            for i in order:
                if i in r:
                    t=ts[i]
                    note='EXTERNAL AUTHORIZATION REQUIRED' if t['external_authorization_required'] else 'local preflight required'
                    print(f'{i} [{t["scope"]}] {t["owner"]}: {t["title"]} ({note})')
            if not r: print('No planned task has all dependencies accepted. Inspect blockers and review state.')
        elif a.packet:
            if a.packet not in ts: raise ValueError(f'unknown task {a.packet}')
            t=dict(ts[a.packet]); t['recorded_state']=s.get(a.packet,{'status':'planned'})
            t['dependency_states']={d:s.get(d,{'status':'planned'}).get('status') for d in t['depends_on']}
            t['ready_for_preflight']=a.packet in r
            t['permission_notice']='No permission granted by this tool. Verify repository state, actual evidence, and local rules before work.'
            print(json.dumps(t,indent=2,ensure_ascii=False))
        elif a.ancestors:
            for i in ancestors(a.ancestors,ts,order): print(f'{i} {ts[i]["title"]}')
        elif a.summary:
            print(f'Graph revision: {g["revision"]}; dispositions, not science completion.')
            for scope in ('core','extension','partner'):
                ids=[i for i,t in ts.items() if t['scope']==scope]
                counts=collections.Counter(s.get(i,{}).get('status','planned') for i in ids)
                print(f'{scope}: {counts["accepted"]}/{len(ids)} accepted; '+', '.join(f'{k}={v}' for k,v in sorted(counts.items())))
        elif a.mermaid:
            print('flowchart TD')
            for i in order:
                t=ts[i]; label=(i+' '+t['title']).replace('"','&quot;')
                print(f'  {i.replace(".","_")}["{label}"]')
            for i in order:
                for d in ts[i]['depends_on']: print(f'  {d.replace(".","_")} --> {i.replace(".","_")}')
        return 0
    except (ValueError, KeyError, TypeError, OSError) as e:
        print(f'ERROR: {e}',file=sys.stderr); return 2


if __name__=='__main__':
    raise SystemExit(main())
