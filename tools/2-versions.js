// Reads which versions each card was printed in, from TCGdex
const fs=require('fs'),path=require('path');const D='work/tdx/data',out={};
const bal=(s,i)=>{let d=0,q='';for(let j=i;j<s.length;j++){const c=s[j];if(q){if(c==='\\')j++;else if(c===q)q=''}else if(c==='"'||c==="'"||c==='`')q=c;else if(c==='['||c==='{')d++;else if(c===']'||c==='}'){if(!--d)return s.slice(i,j+1)}}};
let bad=0;
for(const ser of fs.readdirSync(D)){if(ser.endsWith('.ts')||/Pocket/.test(ser))continue;
 for(const set of fs.readdirSync(D+'/'+ser)){if(!set.endsWith('.ts'))continue;const id=(fs.readFileSync(`${D}/${ser}/${set}`,'utf8').match(/\bid:\s*["'`]([^"'`]+)/)||[])[1];const dir=`${D}/${ser}/${set.slice(0,-3)}`;if(!fs.existsSync(dir))continue;
  const o=out[id]={name:set.slice(0,-3),cards:{}};
  for(const f of fs.readdirSync(dir)){if(!f.endsWith('.ts'))continue;const s=fs.readFileSync(dir+'/'+f,'utf8');
   const nm=(s.match(/name:\s*\{[^}]*?en:\s*(?:"((?:[^"\\]|\\.)*)"|'((?:[^'\\]|\\.)*)'|`([^`]*)`)/)||[]);
   const m=s.match(/^\s*variants\s*:\s*/m);let v=null;
   if(m){const i=m.index+m[0].length;try{v=eval('('+bal(s,i)+')')}catch(e){bad++}}
   const il=s.match(/^\s*illustrator\s*:\s*(?:"([^"]*)"|'([^']*)')/m)||[];o.cards[f.slice(0,-3)]=[nm[1]||nm[2]||nm[3]||'',v,il[1]||il[2]||''];}}}
fs.writeFileSync('work/var.json',JSON.stringify(out));console.log(Object.keys(out).length,'bad',bad);
