import json,sys
r=json.load(open(sys.argv[1]));print(r.pop('ua',''),r.pop('error',''),'font-variant-emoji:',r.pop('fve',''))
for v,q in r.items():print(v,'| Apple:',len(q['apple']),' '.join(q['apple'][:25]),'| other width:',len(q['wide']),'| plain changed:',len(q['plainChanged']),q['plainChanged'][:12])
