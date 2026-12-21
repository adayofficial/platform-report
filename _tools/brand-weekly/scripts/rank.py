# Usage: python3 -I rank.py RAW_DIR ADLIB_JSONL START END OUT_JSON
# RAW_DIR: JSON files saved from get-dataset-items of the instagram tagged scraper ({"items":[...]} or a list)
# ADLIB_JSONL: one line per brand {"handle","brand","adlib_total","adlib_creators":[{"name","start"}]} (starts inside START..END)
# START/END: YYYY-MM-DD (UTC), END inclusive
import json,glob,re,collections,sys,os
raw,adl,START,END,OUT=sys.argv[1:6]
END2=END+'T23:59:59'
items={}
for f in glob.glob(os.path.join(raw,'*')):
    try: d=json.load(open(f))
    except Exception: continue
    for it in (d.get('items',[]) if isinstance(d,dict) else d):
        items[(it.get('inputUrl'),it.get('shortCode'))]=it
by=collections.defaultdict(list)
for (u,s),it in items.items():
    if u: by[u.rstrip('/').split('/')[-1]].append(it)
H=re.compile(r'[가-힣]')
AD=re.compile(r'(#\s*광고|유료\s*광고|\[광고\]|광고\s*포함|협찬|제품\s*(을|를)?\s*제공|제공\s*받|#\s*ad\b|#sponsored|paid partnership|브랜드로부터)',re.I)
NOAD=re.compile(r'(광고\s*(❌|x|X|아님|아니)|내돈내산|협찬\s*(❌|x|X|아님|아니))')
ad={}
if os.path.exists(adl):
    for line in open(adl):
        if line.strip():
            o=json.loads(line); ad[o['handle'].lstrip('@')]=o
out=[]
for b,l in by.items():
    acc=b.split('.')[0].split('_')[0]
    def own(i):
        o=(i.get('ownerUsername') or '').lower(); return o==b or o.startswith(acc)
    win=[i for i in l if START<=(i.get('timestamp') or '')<=END2 and not own(i)]
    kr=[i for i in win if H.search((i.get('caption') or '')+(i.get('ownerFullName') or ''))]
    def collab(i):
        c=i.get('caption') or ''
        return bool(i.get('paidPartnership')) or (AD.search(c) and not NOAD.search(c))
    co=sorted([i for i in kr if collab(i)],key=lambda x:x['timestamp'],reverse=True)
    allts=sorted(i['timestamp'] for i in l if i.get('timestamp'))
    saturated=len(l)>=65 and bool(allts) and allts[0]>=START
    a=ad.get(b,{})
    a_n=len({c['name'] for c in (a.get('adlib_creators') or []) if START<=c.get('start','')<=END})
    out.append(dict(handle=b,tag_collab=len({i['ownerUsername'] for i in co}),kr_taggers=len({i['ownerUsername'] for i in kr}),
        saturated=saturated,covered_from=(allts[0][:10] if saturated else START),ad_new=a_n,ad_total=a.get('adlib_total'),
        score=len({i['ownerUsername'] for i in co})+a_n,
        collabs=[dict(creator=i['ownerUsername'],date=i['timestamp'][:10],paid=bool(i.get('paidPartnership')),code=i['shortCode'],
            type=i.get('type'),productType=i.get('productType'),displayUrl=i.get('displayUrl'),caption=(i.get('caption') or '')[:100].replace('\n',' ')) for i in co]))
out.sort(key=lambda x:(-x['score'],-x['tag_collab']))
json.dump(out,open(OUT,'w'),ensure_ascii=False,indent=1)
for n,o in enumerate(out,1): print(n,o['handle'],'tag',o['tag_collab'],'ad',o['ad_new'],'=',o['score'],'sat' if o['saturated'] else '')
