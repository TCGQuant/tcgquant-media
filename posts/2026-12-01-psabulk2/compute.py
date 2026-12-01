import json,re
pc=json.load(open('pc.json')); cat=json.load(open('cat.json'))
FEE=31.99; CUT='2026-10-02'
LOT=re.compile(r'\b(set|lot|bundle|x2|x3|2x|3x|bgs|cgc|sgc|tag \d|beckett)\b',re.I)
rows=[]
for pid,v in pc.items():
    c=cat[pid]; s=[x for x in v['sales'] if (x[2] or '').count(',')<2][:5]
    lots=[x for x in s if LOT.search(x[2] or '')]
    if len(s)==5 and all(x[0]>=CUT for x in s):
        p10=sum(x[1] for x in s)/5; src='avg5'
    else:
        p10=v['p10']; src='pc'
    p9=v['p9'] or 0
    if not p10: continue
    gem=c['g10']/c['total']
    ev=gem*p10+(1-gem)*p9-c['raw']-FEE
    rows.append(dict(pid=int(pid),name=c['name'],set=c['set'],num=c['num'],raw=c['raw'],p10=round(p10,2),src=src,pcp10=v['p10'],p9=p9,gem=round(gem*100,1),total=c['total'],p10n=c['p10n'],ev=round(ev,2),url=v['url'],sales=s,lotflag=len(lots)))
json.dump(rows,open('rows.json','w'),indent=0)
ok=[r for r in rows if r['p10']<=500 and r['raw']>10 and r['p9']<0.7*r['p10'] and r['p10n']>=50 and r['total']>=100]
ok.sort(key=lambda r:-r['ev'])
for r in ok[:25]:
    print(f"{r['ev']:7.0f} {r['name'][:38]:38} {r['set'][:24]:24} raw {r['raw']:7.2f} p10 {r['p10']:7.2f}({r['src']}, pc {r['pcp10']}) p9 {r['p9']} gem {r['gem']} lots {r['lotflag']}")
print(len(ok))
