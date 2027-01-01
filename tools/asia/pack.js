// node pack.js <lang> : fingerprints for every card that has a picture
const fs=require('fs'),cp=require('child_process'),m=require('/home/claude/pokemon-card-stock/scan-worker.js'),{Worker,isMainThread,parentPort,workerData}=require('worker_threads');
const Z=m.CW*m.CH*3;
if(isMainThread){}
const [l,part,of]=[process.argv[2],+process.argv[3],+process.argv[4]];
const list=JSON.parse(fs.readFileSync(`/tmp/as/todo-${l}.json`)),a=Math.floor(list.length*part/of),z=Math.floor(list.length*(part+1)/of);
const py=cp.spawn('python3',['-W','ignore','/tmp/as/raws.py',l,a,z],{stdio:['ignore','pipe','inherit']});
let buf=[],n=0,o=[fs.openSync(`/tmp/as/${l}-f${part}`,'w'),fs.openSync(`/tmp/as/${l}-a${part}`,'w')];
py.stdout.on('data',d=>{buf.push(d);n+=d.length;if(n<Z)return;let b=Buffer.concat(buf),i=0;for(;i+Z<=b.length;i+=Z)m.pack(Float32Array.from(b.subarray(i,i+Z))).forEach((x,k)=>fs.writeSync(o[k],x));buf=[b.subarray(i)];n=b.length-i});
py.stdout.on('end',()=>console.log(l,part,'end',z-a,n));
