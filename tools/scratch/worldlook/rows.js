const fs=require('fs');const T={f32:Float32Array,u8:Uint8Array};
function dec(s){const k=s.slice(0,s.indexOf(':')),b=Buffer.from(s.slice(k.length+1),'base64');return new T[k](b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength));}
const D=JSON.parse(fs.readFileSync(process.argv[2])),E=JSON.parse(fs.readFileSync(process.argv[3]));
const g=D.grid,a=dec(g.data),b=dec(E.grid.data);
for(let s=0;s<g.n;s++){ const rows=[]; for(let j=0;j<g.H;j++){let n=0;for(let i=0;i<g.W;i++){const c=(s*g.W*g.H+j*g.W+i)*4;const dl=Math.max(Math.abs(a[c]-b[c]),Math.abs(a[c+1]-b[c+1]),Math.abs(a[c+2]-b[c+2]));if(dl>1e-6)n++;} if(n)rows.push(j+':'+n);} console.log('slice',s,'rows(z = '+g.oz+' + j):',rows.join(' ')); }
