"""Offline structural checks. Use Python 3.10+ without -O. No credentials needed."""
import json, re
from collections import Counter
from pathlib import Path
from graphlib import TopologicalSorter

root = Path(__file__).resolve().parent
report = root / 'Netflix.Report'
base = report / 'definition'

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def literal(x):
    return x['expr']['Literal']['Value'].strip("'")

assert (root/read(root/'Netflix.pbip')['artifacts'][0]['report']['path']) == report
modeldir = (report/read(report/'definition.pbir')['datasetReference']['byPath']['path']).resolve()
assert (modeldir/'definition.pbism').is_file() and not (report/'report.json').exists()
tables = read(modeldir/'model.bim')['model']['tables']
measures = {m['name']:m for t in tables for m in t.get('measures',[])}
columns = {t['name']:{c['name'] for c in t['columns']} for t in tables}
deps = {}
for name,m in measures.items():
    body=m['expression']
    for tab,col in re.findall(r"'([^']+)'\[([^]]+)\]",body):
        assert col in columns[tab],(name,tab,col)
    deps[name]=set(re.findall(r"(?<!')\[([^]]+)\]",body))
    assert deps[name]<=measures.keys(),(name,deps[name]-measures.keys())
list(TopologicalSorter(deps).static_order())
print('PASS',len(measures),'measure references and acyclic dependencies')
resources=set()
for package in read(base/'report.json')['resourcePackages']:
    for r in package['items']:
        assert (report/'StaticResources'/package['name']/r['path']).is_file()
        resources.add(r['name'])
order=read(base/'pages/pages.json')['pageOrder']
assert len(order)==4
groups=Counter()
kinds=Counter()
links=0
for idx,p in enumerate(order):
    folder=base/'pages'/p
    page=read(folder/'page.json')
    vs={v['name']:v for v in map(read,folder.glob('visuals/*/visual.json'))}
    assert page['name']==p
    if idx<3:
        image=page['objects']['background'][0]['properties']['image']['image']
        assert image['url']['expr']['ResourcePackageItem']['ItemName'] in resources
    else:
        assert page['type']=='Tooltip' and page['visibility']=='HiddenInViewMode'
    nav=set()
    resets=set()
    sliders=set()
    for key,v in vs.items():
        assert (folder/'visuals'/key/'visual.json').is_file()
        rect=v['position']
        for axis,dim in [('x','width'),('y','height')]:
            assert 0<=rect[axis]<rect[axis]+rect[dim]<=page[dim]
        obj=v['visual']
        kind=obj['visualType']
        kinds[kind]+=1
        co=obj['visualContainerObjects']
        if kind=='slicer':
            groups[obj['syncGroup']['groupName']]+=1
            sliders.add(key)
        if kind=='actionButton':
            action=co['visualLink'][0]['properties']
            if 'navigationSection' in action:
                nav.add(literal(action['navigationSection']))
            else:
                bm=read(base/'bookmarks'/(literal(action['bookmark'])+'.bookmark.json'))
                assert bm['explorationState']['activeSection']==p
                resets.update(bm['options']['targetVisualNames'])
        if 'visualTooltip' in co:
            assert literal(co['visualTooltip'][0]['properties']['section'])==order[3]
        for role in obj.get('query',{}).get('queryState',{}).values():
            for proj in role['projections']:
                for typ,field in proj['field'].items():
                    tab=field['Expression']['SourceRef']['Entity']
                    name=field['Property']
                    assert name in (columns[tab] if typ=='Column' else measures)
    for pair in page['visualInteractions']:
        assert pair['source'] in vs and pair['target'] in vs and pair['source']!=pair['target']
        links+=1
    if idx<3:
        assert nav==set(order[:3]) and resets==sliders and len(sliders)==3
    print('PASS',page['displayName'],len(vs),'visuals')
assert groups==dict(Format=3,Country=3,Genre=3)
print('PASS',links,'filter links, navigation, reset targets, tooltip, bounds and bindings')
print(dict(kinds))
