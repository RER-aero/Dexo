const fs=require('fs'),m=require('/home/claude/pokemon-card-stock/scan-worker.js');
const part=+process.argv[2],of=2,Z=m.CW*m.CH*3,have=JSON.parse(fs.readFileSync('/tmp/ja/have.json')),fd=fs.openSync('/tmp/ja/pics.raw');
const E='/tmp/ja/en/',ids=JSON.parse(fs.readFileSync(E+'scan-cards.json'));
m.unpack(new Uint8Array(fs.readFileSync(E+'scan-cards.bin')),new Uint8Array(fs.readFileSync(E+'scan-art.bin')));
const name=i=>{const g=ids.findLast(x=>x[1]<=i);return g[0]+'/'+g[2][i-g[1]]},out=[],b=Buffer.alloc(Z),n=m.all();
const a=Math.floor(have.length*part/of),z=Math.floor(have.length*(part+1)/of),t=Date.now();
const pk=[fs.openSync('/tmp/ja/full'+part,'w'),fs.openSync('/tmp/ja/art'+part,'w')];
for(let k=a;k<z;k++){fs.readSync(fd,b,0,Z,k*Z);const p=Float32Array.from(b);m.pack(p).forEach((x,i)=>fs.writeSync(pk[i],x));
 const s=m.soften(Float32Array.from(b));out.push([have[k][0],m.find(s,0,n,m.ART).slice(0,4).map(x=>[name(x[0]),x[1]]),m.find(s,0,n).slice(0,3).map(x=>[name(x[0]),x[1]])]);
 if((k-a)%200==0)console.log(k,Math.round((Date.now()-t)/1000))}
fs.writeFileSync('/tmp/ja/m'+part+'.json',JSON.stringify(out));console.log('end');
