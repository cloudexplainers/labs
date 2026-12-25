import json,urllib.request as u,concurrent.futures as cf,sys
def g(x):
  try: return json.load(u.urlopen(u.Request(x,headers={'User-Agent':'lab/1.0'}),timeout=20))
  except Exception as e: return {}
links=set()
for q in ['tenancy agreement template','job application form word','letter template','household budget guide','travel information leaflet','risk assessment template','apprenticeship guide word version']:
  for r in g('https://www.gov.uk/api/search.json?count=30&q='+q.replace(' ','+')).get('results',[]): links.add(r['link'])
def f(l):
  d=g('https://www.gov.uk/api/content'+l).get('details',{}) or {}
  a=d.get('attachments') or []
  w=[x for x in a if str(x.get('url','')).endswith('.docx')]; p=[x for x in a if str(x.get('url','')).endswith('.pdf')]
  return (l,[(x['url'],x.get('file_size')) for x in w],[(x['url'],x.get('number_of_pages')) for x in p]) if w and p else None
with cf.ThreadPoolExecutor(8) as ex:
  for r in ex.map(f,sorted(links)):
    if r: print(r[0]); [print('   W',*x) for x in r[1][:3]]; [print('   P',*x) for x in r[2][:3]]
print(len(links))
