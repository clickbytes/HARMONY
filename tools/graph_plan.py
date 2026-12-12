#!/usr/bin/env python3
"""Read-only helper for the proposed HARMONY task DAG; not an agent executor."""
import argparse
import collections
from datetime import datetime, timezone
import hashlib
import json
import math
import re
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
STATUSES = {'planned', 'in_progress', 'blocked', 'accepted', 'rejected', 'deferred'}
OUTCOMES = {'engineering_only', 'supported', 'bounded_negative', 'inconclusive'}
SCOPES = {'core', 'extension', 'partner'}


def parse_json(text):
    def strict(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                raise ValueError(f'duplicate JSON key: {k}')
            d[k] = v
        return d
    def finite(token):
        value = float(token)
        if not math.isfinite(value):
            raise ValueError(f'nonfinite JSON value: {token}')
        return value

    return json.loads(text, object_pairs_hook=strict, parse_float=finite, parse_constant=finite)


def load_json(path):
    return parse_json(Path(path).read_text(encoding='utf-8'))


def validate_graph(g):
    if not isinstance(g, dict) or g.get('format') != 'harmony.graph-plan/1-proposal':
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
        if type(t.get('external_authorization_required')) is not bool:
            raise ValueError(f'invalid authority flag: {i}')
        if not isinstance(t.get('advisers'), list):
            raise ValueError(f'invalid advisers: {i}')
        for name in [t['owner'], *t['advisers']]:
            if (not isinstance(name, str) or not name.strip()
                    or name.strip().casefold().split('/')[-1] in {v.casefold() for v in readonly}):
                raise ValueError(f'forbidden owner or adviser: {i}')
        if t['owner'] != 'HARMONY' and (not t['external_authorization_required'] or t['scope'] != 'partner'):
            raise ValueError(f'upstream task lacks conditional authority: {i}')
        for field in ('title','owner','action','acceptance','stop_rule'):
            if not isinstance(t[field], str) or not t[field].strip():
                raise ValueError(f'empty {field}: {i}')
        if (not isinstance(t['outputs'], list) or not t['outputs']
                or any(not isinstance(x, str) or not x.strip() for x in t['outputs'])):
            raise ValueError(f'empty outputs: {i}')
        ds=t['depends_on']
        if not isinstance(ds, list) or len(set(ds)) != len(ds):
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


def utc(text):
    if not isinstance(text, str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ', text):
        raise ValueError('expected UTC timestamp YYYY-MM-DDTHH:MM:SSZ')
    return datetime.fromisoformat(text[:-1] + '+00:00')


def validate_state(state, g, ts, now=None):
    if not isinstance(state, dict):
        raise ValueError('invalid state object')
    active = set()
    now = now or datetime.now(timezone.utc)
    if state.get('format')!='harmony.task-state/1-proposal' or state.get('graph_revision')!=g['revision']:
        raise ValueError('state format or graph revision mismatch')
    s=state['tasks']
    if not isinstance(s,dict):
        raise ValueError('state tasks must be an object')
    for i,r in s.items():
        if i not in ts or not isinstance(r, dict) or r.get('status') not in STATUSES:
            raise ValueError(f'unknown task or status in state: {i}')
        if r['status'] in {'in_progress', 'accepted'}:
            if ts[i]['external_authorization_required'] and not (
                    isinstance(r.get('authority_ref'), str) and r['authority_ref'].strip()):
                raise ValueError(f'external task lacks recorded authority reference: {i}')
            for d in ts[i]['depends_on']:
                prerequisite = s.get(d)
                if not isinstance(prerequisite, dict) or prerequisite.get('status') != 'accepted':
                    raise ValueError(f'{i} has unresolved dependency: {d}')
        if r['status'] == 'in_progress':
            lease = r.get('lease')
            if (not isinstance(lease, dict) or not isinstance(lease.get('writer'), str)
                    or not lease['writer'].strip()
                    or type(lease.get('attempt')) is not int
                    or type(lease.get('max_attempts')) is not int
                    or not 1 <= lease['attempt'] <= lease['max_attempts'] <= 3):
                raise ValueError(f'invalid lease or retry budget: {i}')
            if not utc(lease.get('started_utc')) <= now < utc(lease.get('expires_utc')):
                raise ValueError(f'stale or future lease: {i}')
            owner = ts[i]['owner'].strip().casefold()
            if owner in active:
                raise ValueError(f'concurrent leases for {owner}')
            active.add(owner)
        elif 'lease' in r:
            raise ValueError(f'inactive lease: {i}')
        if r['status']=='accepted':
            if r.get('outcome') not in OUTCOMES:
                raise ValueError(f'accepted task without disposition: {i}')
            for k in ('review_ref','reviewer','reviewed_revision'):
                if not isinstance(r.get(k),str) or not r[k].strip():
                    raise ValueError(f'accepted task missing {k}: {i}')
            refs=r.get('evidence_refs')
            if not isinstance(refs,list) or not refs or any(not isinstance(x,str) or not x.strip() for x in refs):
                raise ValueError(f'accepted task missing evidence_refs: {i}')

    return s


def file_digest(path):
    return hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def evidence_path(root, name):
    parts = name.split('/')
    if any(p in ('', '.', '..') or p.endswith((' ', '.'))
           or any(c in p for c in '\\:*?"<>|\0') for p in parts):
        raise ValueError(f'unsafe evidence reference: {name}')
    path = root.joinpath(*parts)
    if path.resolve() != path or not path.is_file() or not path.stat().st_size:
        raise ValueError(f'missing or indirect evidence: {name}')
    return path


def review_digest(root, task, record, writer):
    if record['status'] != 'accepted':
        return None
    if record['review_ref'] != f'research/reviews/{task}.md':
        raise ValueError(f'unexpected review reference: {task}')
    review = evidence_path(root, record['review_ref'])
    text = review.read_text(encoding='utf-8')
    if (writer.strip().casefold() == record['reviewer'].strip().casefold()
            or not re.search(r'(?<![\w./-])' + re.escape(record['reviewer']) + r'(?![\w/-]|\.\w)', text)
            or task not in text):
        raise ValueError(f'review attribution mismatch: {task}')
    for name in record['evidence_refs']:
        evidence_path(root, name)
    return file_digest(review)


def ledger_header(graph, graph_path, tasks):
    return {'format': 'harmony.task-events/1', 'revision': graph['revision'],
            'graph_sha256_lf': file_digest(graph_path),
            'denominators': dict(collections.Counter(t['scope'] for t in tasks.values()))}


def check_events(events, graph, graph_path, tasks, snapshot, root, now=None):
    """Replay the append-only local record. Attribution is not authentication."""
    if not events or events[0] != ledger_header(graph, graph_path, tasks):
        raise ValueError('ledger baseline mismatch')
    now = now or datetime.now(timezone.utc)
    state = {'format': 'harmony.task-state/1-proposal', 'graph_revision': graph['revision'],
             'tasks': {}}
    previous = None
    attempts = {}
    for number, event in enumerate(events[1:], 1):
        if (not isinstance(event, dict) or type(event.get('sequence')) is not int
                or event['sequence'] != number):
            raise ValueError('invalid ledger sequence')
        when = utc(event['recorded_utc'])
        if when > now or (previous and previous > when):
            raise ValueError('invalid event ordering')
        previous = when
        task, record, writer = event['task'], event['record'], event['writer']
        if not isinstance(writer, str) or not writer.strip():
            raise ValueError('missing writer')
        old = state['tasks'].get(task, {'status': 'planned'})
        state['tasks'][task] = record
        validate_state(state, graph, tasks, when)
        if old['status'] in {'accepted', 'rejected'} or old['status'] == record['status']:
            raise ValueError(f'duplicate or terminal transition: {task}')
        if old['status'] == 'in_progress':
            if old['lease']['writer'] != writer:
                raise ValueError('lease writer mismatch')
            if record['status'] not in {'accepted', 'rejected', 'blocked'}:
                raise ValueError('record a blocked disposition before retry')
        if task in attempts and record['status'] == 'planned':
            if attempts[task][0] >= attempts[task][1]:
                raise ValueError('exhausted retry budget')
        if record['status'] == 'in_progress':
            lease = record['lease']
            attempt, budget = attempts.get(task, (0, lease['max_attempts']))
            if (lease['attempt'] != attempt + 1 or lease['max_attempts'] != budget
                    or lease['writer'] != writer):
                raise ValueError('lease sequence or writer mismatch')
            attempts[task] = (attempt + 1, budget)
        if event['review_sha256_lf'] != review_digest(root, task, record, writer):
            raise ValueError(f'review digest mismatch: {task}')
    validate_state(state, graph, tasks, now)
    if state['tasks'] != snapshot:
        raise ValueError('ledger and state snapshot disagree')


def reviewed_state(graph_path, state_path, graph, tasks, event_path=None):
    snapshot = validate_state(load_json(state_path), graph, tasks)
    if event_path is None:
        if state_path.resolve() != ROOT.parent / 'research/task-state.json':
            raise ValueError('alternate state requires --events')
        event_path = ROOT.parent / 'research/task-events.jsonl'
    events = [parse_json(line) for line in event_path.read_text(encoding='utf-8').splitlines()]
    check_events(events, graph, graph_path, tasks, snapshot, ROOT.parent)
    return snapshot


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
    p.add_argument('--events', type=Path, help='event log for --state (automatic for canonical state)')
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
        if a.events and not a.state:
            raise ValueError('--events requires --state')
        s=reviewed_state(a.graph, a.state, g, ts, a.events) if a.state else {}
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
    except (ValueError, KeyError, TypeError, OSError, AttributeError, RecursionError) as e:
        print(f'ERROR: {e}',file=sys.stderr); return 2


if __name__=='__main__':
    raise SystemExit(main())
