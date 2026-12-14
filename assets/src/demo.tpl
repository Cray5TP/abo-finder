<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css">
<style>
.frame{width:960px;height:540px;padding:24px}
.win{height:100%;display:flex;flex-direction:column;overflow:hidden}
.bar{height:34px;display:flex;align-items:center;gap:8px;padding:0 14px;border-bottom:1px solid var(--line)}
.bar i{width:12px;height:12px;border-radius:50%;background:#3a3a3a}
.bar span{margin-left:10px;font:500 12px 'JetBrains Mono';color:var(--text-tertiary)}
pre{padding:14px 18px 6px;font:400 10.5px/1.6 'JetBrains Mono';color:#cfcfcf;white-space:pre;overflow:hidden;height:150px}
.p{color:var(--haiku)} .c{color:var(--text-primary)}
.cur{display:inline-block;width:7px;height:13px;background:#cfcfcf;vertical-align:-2px}
.grid{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;padding:8px 18px 12px}
.grid div{opacity:0;transform:translateY(8px);background:#e9e8e5;border-radius:8px;overflow:hidden}
.grid img{width:100%;display:block}.grid span{display:block;background:#fff;color:#222;font:500 9px 'JetBrains Mono';padding:4px 6px}
.foot{padding:0 18px 12px}
</style></head><body><div class="frame"><div class="card win">
<div class="bar"><i></i><i></i><i></i><span>~ — abo-finder</span></div><pre id="t"></pre>
<div class="grid" id="g"></div><div class="foot">3D models: Amazon Berkeley Objects (c) Amazon.com, CC BY 4.0, via codepawl/abo-glb</div></div></div>
<script>
const LINES=@@LINES@@, IDS=@@IDS@@;
const CMD="python -m abo_finder search sofa --max-size 2.5 -n 6", CPS=34, T0=0.5, TYPED=T0+CMD.length/CPS;
document.getElementById('g').innerHTML=IDS.map(i=>`<div><img src="../../out/cache/thumbs/${i}.webp"><span>${i}</span></div>`).join("");
function render(t){
  const n=Math.max(0,Math.min(CMD.length,Math.floor((t-T0)*CPS)));
  let h=`<span class='p'>$</span> <span class='c'>${CMD.slice(0,n)}</span>`;
  if(t>TYPED+0.3){const k=Math.min(LINES.length,Math.floor((t-TYPED-0.3)*5)+1);h+="\n"+LINES.slice(0,k).join("\n");}
  else h+=`<span class="cur"></span>`;
  document.getElementById('t').innerHTML=h;
  [...document.getElementById('g').children].forEach((e,i)=>{const a=Math.min(1,Math.max(0,(t-(TYPED+2.2+i*0.45))/0.4));e.style.opacity=a;e.style.transform=`translateY(${8*(1-a)}px)`;});
}
render(0);
</script></body></html>
