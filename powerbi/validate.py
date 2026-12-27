"""Check the snapshot in MySQL or read its ordered INTO OUTFILE exports."""
import csv, json, argparse, getpass, re
from collections import Counter
from datetime import date
from decimal import Decimal
from pathlib import Path

root = Path(__file__).resolve().parent
model = json.loads((root/'Netflix.SemanticModel/model.bim').read_text())['model']
parser = argparse.ArgumentParser()
parser.add_argument('--host', default='localhost')
parser.add_argument('--user', default='root')
parser.add_argument('--exports', type=Path)
args = parser.parse_args()
if not args.exports:
    import mysql.connector
    con = mysql.connector.connect(host=args.host,user=args.user,database='netflix_analytics',
                                  password=getpass.getpass(),charset='utf8mb4')
    cur = con.cursor()
data, types = {}, {}
for i,t in enumerate(model['tables']):
    name = t['name']
    cols = [c['sourceColumn'] for c in t['columns']]
    types[name] = {c['name']:c['dataType'] for c in t['columns']}
    if name=='ReviewBand':
        assert '{{90},{100},{110}}' in t['partitions'][0]['source']['expression']
        continue
    if args.exports:
        with (args.exports/f'result{i}').open(encoding='utf8',newline='') as f:
            rows = list(csv.reader(f,delimiter='\t',escapechar=chr(92),quoting=csv.QUOTE_NONE))
        if name=='Performance':
            for row in rows:
                if row[1]=='N': row[1]=None
    else:
        sql = t['partitions'][0]['source']['expression'].split('Query="')[1].split('"')[0]
        cur.execute(sql)
        assert list(cur.column_names)==cols
        rows = [[None if x is None else str(x) for x in row] for row in cur.fetchall()]
    data[name] = [dict(zip(cols,row,strict=True)) for row in rows]
if not args.exports: con.close()
assert len(model['tables'])==12 and len(data)==11 and len(model['relationships'])==10
expected = {('Performance','Title','ShowID'),('Performance','Calendar','AddedDate')}
dims = ['Genre','Country','Actor','Director']
for d in dims:
    expected.update([('Title'+d,d,d+'Key'),('Title'+d,'Title','ShowID')])
    pairs = data['Title'+d]
    assert len({tuple(row.values()) for row in pairs})==len(pairs)
    assert len({x[d+'Name'].casefold() for x in data[d]})==len(data[d])
for r in model['relationships']:
    a,b,k = r['fromTable'],r['toTable'],r['fromColumn']
    expected.remove((a,b,k))
    assert r['isActive'] and r['fromCardinality']=='many' and r['toCardinality']=='one'
    assert r['toColumn']==k and types[a][k]==types[b][k]
    both = a.startswith('Title') and b=='Title'
    assert r['crossFilteringBehavior']==('bothDirections' if both else 'oneDirection')
    keys = [x[k] for x in data[b]]
    refs = [x[k] for x in data[a]]
    assert all(keys) and len(keys)==len(set(keys))
    assert not (set(refs)-set(keys)-{None})
    assert refs.count(None)==(10 if k=='AddedDate' else 0)
    if b in dims: assert set(keys)==set(refs)
    print(f'PASS  {b} -> {a}  {k}: {len(keys):,} keys, {len(refs):,} rows, {refs.count(None)} nulls')
assert not expected
cal = sorted(date.fromisoformat(x['AddedDate']) for x in data['Calendar'])
assert cal[0]==date(2008,1,1) and cal[-1]==date(2021,12,31)
assert len(cal)==(cal[-1]-cal[0]).days+1
fact = {r['ShowID']:r for r in data['Performance']}
assert len(fact)==len(data['Performance'])==len(data['Title'])==8807
tags = Counter(x['ShowID'] for x in data['TitleGenre'])
assert all(int(r['GenreCount'])==tags[s] for s,r in fact.items())
def selected(d,*names):
    ids = {x[d+'Key'] for x in data[d] if x[d+'Name'] in names}
    return {x['ShowID'] for x in data['Title'+d] if x[d+'Key'] in ids}
def totals(ids):
    rows = [fact[s] for s in ids]
    spend = sum(Decimal(x['ProductionM'])+Decimal(x['MarketingM']) for x in rows)
    return len(ids),spend,sum(Decimal(x['RevenueM']) for x in rows)-spend
assert totals(fact)==(8807,884747,1133267)
assert len(selected('Director','Rajiv Chilaka'))==22
assert len(selected('Country','India') & selected('Actor','Anupam Kher') &
           {r['ShowID'] for r in data['Title'] if r['FormatType']=='Movie'})==40
assert sum((r['AddedDate'] or '').startswith('2020') for r in fact.values())==1879
ids = selected('Country','India') & selected('Genre','Dramas','Comedies')
assert totals(ids)==(809,82101,103508)
print('India AND (Dramas OR Comedies) | titles, spend and profit in USD millions:', *totals(ids))
print('PASS  calendar, unique title grain, genre weights, investment, actor, director and date checks')
# Report-specific data baselines. These independently check inputs, not DAX evaluation.
months = Counter(row['AddedDate'][:7] for row in fact.values() if row['AddedDate'] and row['AddedDate'][5:] <= '09-25')
assert [sum(months[f'{y}-{m:02}'] for m in range(1,10)) for y in [2020,2021]]==[1363,1498]
assert Counter(x['Rating'] for x in data['Title'])['TV-MA']==3207
assert Counter(x['FormatType'] for x in data['Title'] if x['Rating']=='TV-MA')=={'Movie':2062,'TV Show':1145}
losses=[]
for x in fact.values():
    spend=Decimal(x['ProductionM'])+Decimal(x['MarketingM'])
    loss=spend-Decimal(x['RevenueM'])
    if loss>0: losses.append((spend,loss))
for cutoff,num,amount in [(90,374,6090),(100,333,5477),(110,293,4791)]:
    queue=[loss for spend,loss in losses if spend>=cutoff]
    assert (len(queue),sum(queue))==(num,amount)
print('PASS  matched dates, TV-MA breakdown and all three budget cutoffs')
