import json,urllib.request as u,concurrent.futures as cf,re,zipfile,io,os
def raw(x,t=20):
  try: return u.urlopen(u.Request(x,headers={'User-Agent':'lab/1.0'}),timeout=t).read()
  except Exception: return b''
def g(x):
  try: return json.loads(raw(x))
  except Exception: return {}
links=set()
Q=['template','letter template','form word','guide template','risk assessment template','job description','application form','checklist template','plan template','report template','agreement template','leaflet','policy template','meeting minutes','example letter','easy read','survey form','statement template','guidance word','charter','proposal template','grant application form','privacy notice','contract template']
for r in cf.ThreadPoolExecutor(8).map(lambda q:g('https://www.gov.uk/api/search.json?count=60&q='+q.replace(' ','+')),Q):
  for x in r.get('results',[]): links.add(x['link'])
def f(l):
  d=g('https://www.gov.uk/api/content'+l).get('details',{}) or {}
  return [x['url'] for x in (d.get('attachments') or []) if str(x.get('url','')).endswith('.docx')][:2]
urls=set()
for r in cf.ThreadPoolExecutor(12).map(f,sorted(links)): urls.update(r)
print(len(links),'pages',len(urls),'docx')
out=[]
def h(url):
  b=raw(url,25)
  try:
    z=zipfile.ZipFile(io.BytesIO(b)); a=z.read('docProps/app.xml').decode()
    app=re.search(r'<Application>([^<]*)',a); pg=re.search(r'<Pages>(\d+)',a)
    s=z.read('word/document.xml').decode('utf8','ignore'); st=z.read('word/styles.xml').decode('utf8','ignore')
    th=''.join(z.read(n).decode('utf8','ignore') for n in z.namelist() if re.match(r'word/theme/theme1.xml',n))
    minor=re.search(r'<a:minorFont>.*?<a:latin typeface="([^"]*)"',th,re.S); dr=re.search(r'<w:rPrDefault>.*?</w:rPrDefault>',st,re.S)
    dfont=(re.search(r'w:ascii="([^"]*)"',dr.group(0)) if dr else None); usesminor=bool(dr and 'minorHAnsi' in dr.group(0))
    base=dfont.group(1) if dfont else (minor.group(1) if usesminor and minor else '?')
    return dict(url=url,app=app and app.group(1),pages=pg and int(pg.group(1)),base=base,aptos='Aptos' in s+st,arial=s.count('Arial'),n=len(s),cal=(s+st).count('Calibri'),b=b)
  except Exception as e: return None
i=0
for r in cf.ThreadPoolExecutor(10).map(h,sorted(urls)):
  if r and r['app'] and 'Word' in r['app'] and r['pages']:
    b=r.pop('b'); i+=1; r['f']=f'{i:03d}.docx'; open('/tmp/lab/files/docx/'+r['f'],'wb').write(b); out.append(r)
json.dump(out,open('/tmp/lab/files/docx/index.json','w'),indent=0)
from collections import Counter
print(len(out),Counter(r['base'] for r in out))
