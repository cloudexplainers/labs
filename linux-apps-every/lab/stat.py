import json
I={r['f'][:3]:r for r in json.load(open('/tmp/lab/files/docx/index.json'))}
def L(n): return {a.split()[0]:int(a.split()[1]) for a in open(f'/tmp/lab/files/docx/{n}.txt') if len(a.split())==2}
a,b=L('fresh'),L('fonts'); print(len(a),len(b))
for g in ['Calibri','Arial','Times New Roman','Aptos']:
  k=[x for x in I if x in a and x in b and I[x]['base']==g]
  print(g,len(k),'fresh match',sum(a[x]==I[x]['pages'] for x in k),'fonts match',sum(b[x]==I[x]['pages'] for x in k),'longer fresh',sum(a[x]>I[x]['pages'] for x in k),'longer fonts',sum(b[x]>I[x]['pages'] for x in k),'changed',sum(a[x]!=b[x] for x in k))
