from pathlib import Path
import json,re,graphlib,subprocess
base="5311dea4728fffb299557c1667ed35a24b2fc198"
def source(name):
    return subprocess.check_output(['git', 'show', base+':'+name])
p=Path('docs/ITERATIONS.md')
md=p.read_text(encoding='utf8')
t={r['id']:r for r in json.loads(source('research/graph-plan.json'))['tasks']}
done=set(json.loads(source('research/task-state.json'))['tasks'])
g={i:set(r['depends_on']) for i,r in t.items()}
levels={};anc={}
for i in graphlib.TopologicalSorter(g).static_order():
    levels[i]=0 if i in done else 1+max([levels[k] for k in g[i]]+[0])
    anc[i]=set() if i in done else {i}.union(*(anc[k] for k in g[i]))
anchors=re.findall(r'<a id="([^"]+)"></a>',md)
assert len(anchors)==len(set(anchors))
for ref in re.findall(r'\]\(([^)]+)\)',md):
    assert (ref[1:] in anchors if ref.startswith('#') else (p.parent/ref).is_file()),ref
def ids(line):return re.findall(r'\[(G\d\d\.\d\d)\]',line)
def lines(key):return [r for r in md.split('<a id="'+key+'"></a>')[1].split('<a id="')[0].splitlines() if r.startswith('| ')][2:]
todo=set(t)-done; nodes=0
for i in t:
    block=md.split('<a id="'+i.lower().replace('.','')+'"></a>')[1].split('<a id="')[0]
    row=block.split('\n')[0] if i in done else block.split('\n')[3]
    assert ids(row)[int(i in done):]==t[i]['depends_on'],(i,row)
    if i not in done:
        assert 'Level '+str(levels[i])+' ' in row
        assert all(chr(96)+q+chr(96) in block for q in t[i]['outputs'])
    nodes+=len(g[i])
seq=set(done)
for row in lines('order'):
    i,=ids(row)
    assert i not in seq and g[i]<=seq and t[i]['scope']=='core',i
    seq.add(i)
assert seq=={i for i in t if t[i]['scope']=='core'}
for row in lines('routes'):
    i,=ids(row)
    assert [int(j) for j in row.split('|')[2:4]]==[len(anc[i]),levels[i]]
seen=[]
for row in lines('levels'):
    n=int(row.split('|')[1])
    for i in ids(row):
        assert levels[i]==n
        seen.append(i)
assert sorted(seen)==sorted(todo)
report=Path('research/runs/report.html')
old=source('research/runs/report.html')
def data(b):return b.split(b'id="samples">')[1].split(b'</script>')[0]
assert data(old)==data(report.read_bytes())
print('all anchors, paths, levels, outputs, route counts, 25 core positions,',len(t),'tasks,',nodes,'edges and unchanged report data verified')
