import json,sys,os
for l in sys.argv[1:]:
    g=json.load(open('/tmp/as/got.json'));p={'ja':'ja','ko':'ko','zh':'zh'}[l]
    t=[k for k,v in g.items() if v and k.startswith(p) and os.path.exists('/tmp/as/pic/'+k.replace('/','__')+'.jpg')]
    json.dump(t,open(f'/tmp/as/todo-{l}.json','w'));print(l,len(t))
