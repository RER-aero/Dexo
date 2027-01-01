import json,sys
from PIL import Image
l,a,z=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
for k in json.load(open(f'/tmp/as/todo-{l}.json'))[a:z]:
    i=Image.open('/tmp/as/pic/'+k.replace('/','__')+'.jpg').convert('RGB');b=i.resize((310,433));b.paste(i,(30,42));sys.stdout.buffer.write(b.tobytes())
