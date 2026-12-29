import json,sys
r=json.load(open(sys.argv[1]));print(r.get('ua'),r.get('error'))
for v in('now','default','glyph'):
    q=r.get(v)
    if q:print(v,'| Apple:',len(q['apple']),' '.join(q['apple'][:400]),'\n   | other width:',len(q['wide']),' '.join(q['wide'][:60]),'\n   | plain changed:',q['plainChanged'])
