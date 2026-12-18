"""Trilingual page for ARA 1470 (EN default, PT, ES): night schedule grid."""
PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 1470 — Observatory Scheduler</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;background:radial-gradient(900px 500px at 8% -10%,#0c4a6e,transparent),radial-gradient(800px 520px at 112% 112%,#082f49,transparent),#030b16;color:#eaf6ff}
.wrap{max-width:1180px;margin:auto;padding:22px}header{display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between}
.pill{display:inline-flex;flex-wrap:wrap;gap:6px;background:rgba(255,255,255,.07);border:1px solid rgba(56,189,248,.35);border-radius:999px;padding:6px;backdrop-filter:blur(12px)}
.pill button{border:0;border-radius:999px;padding:8px 16px;background:transparent;color:#bae6fd;font-weight:700;cursor:pointer}
.pill button.on{background:linear-gradient(90deg,#38bdf8,#818cf8);color:#04101f}
h1{font-size:clamp(30px,5vw,52px);margin:18px 0 4px}.sub{color:#a8cfe8;max-width:760px;line-height:1.55}
.card{background:rgba(255,255,255,.06);border:1px solid rgba(56,189,248,.28);border-radius:26px;padding:22px;backdrop-filter:blur(14px);margin-top:18px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px}
.kpi{background:rgba(56,189,248,.08);border:1px solid rgba(56,189,248,.3);border-radius:20px;padding:16px}
.kpi b{font-size:32px;display:block;color:#7dd3fc}.kpi span{color:#a8cfe8;font-size:12px;text-transform:uppercase;letter-spacing:.08em}
.axis{display:flex;justify-content:space-between;color:#7dd3fc;font:12px monospace;margin:6px 0 4px 150px}
.row{display:flex;align-items:center;gap:12px;margin-top:10px}
.row .name{flex:0 0 138px;font-size:13px;color:#bae6fd;overflow-wrap:anywhere}
.track{position:relative;flex:1;height:46px;border-radius:12px;background:repeating-linear-gradient(90deg,#0a2238 0,#0a2238 calc(100%/12 - 1px),#1e3a52 calc(100%/12 - 1px),#1e3a52 calc(100%/12));border:1px solid rgba(56,189,248,.25)}
.blk{position:absolute;top:5px;height:34px;border-radius:9px;background:linear-gradient(90deg,#38bdf8,#818cf8);color:#04101f;font-size:11px;font-weight:700;padding:3px 7px;overflow:hidden;cursor:pointer;border:0;text-align:left}
.blk.sel{outline:3px solid #e0f2fe}
@media(max-width:640px){.axis{margin-left:0}.row{flex-direction:column;align-items:stretch}.row .name{flex:none}}
.item{display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;padding:12px 15px;border-radius:15px;background:rgba(255,255,255,.05);margin-top:9px;border:1px solid transparent}
.item.sel{border-color:#38bdf8}.rej{border-color:rgba(248,113,113,.4)}
textarea{width:100%;min-height:130px;border-radius:16px;border:1px solid rgba(56,189,248,.35);background:#04101f;color:#eaf6ff;padding:14px;font-family:monospace}
.btn{border:0;border-radius:999px;padding:12px 22px;font-weight:800;background:linear-gradient(90deg,#38bdf8,#818cf8);color:#04101f;cursor:pointer;margin-top:12px}
.note{color:#93b8d4;font-size:14px;line-height:1.55;margin-top:14px}
</style></head><body><div class="wrap">
<header><div class="pill"><strong style="padding:8px 10px">ARA 1470</strong></div>
<nav class="pill"><button data-lang="en">EN</button><button data-lang="pt">PT</button><button data-lang="es">ES</button></nav></header>
<h1 data-i18n="title"></h1><p class="sub" data-i18n="subtitle"></p>
<section class="card"><h2 data-i18n="grid"></h2>
<div class="axis"><span>18:00</span><span>20:00</span><span>22:00</span><span>00:00</span><span>02:00</span><span>04:00</span><span>06:00</span></div>
<div id="rows"></div><p class="note" data-i18n="gridhint"></p></section>
<section class="card"><h2 data-i18n="indicators"></h2><div class="kpis">
<div class="kpi"><span data-i18n="sessions"></span><b id="k-acc">–</b></div>
<div class="kpi"><span data-i18n="rejectedcount"></span><b id="k-rej">–</b></div>
<div class="kpi"><span data-i18n="totalhours"></span><b id="k-hours">–</b></div>
<div class="kpi"><span data-i18n="utilization"></span><b id="k-util">–</b></div></div>
<h2 data-i18n="acceptedlist"></h2><div id="accepted"></div>
<h2 data-i18n="rejectedlist"></h2><div id="rejected"></div>
<h2 data-i18n="gaps"></h2><div id="gaplist"></div></section>
<section class="card"><h2 data-i18n="try"></h2><p class="note" data-i18n="tryhint"></p>
<textarea id="input"></textarea><br><button class="btn" id="run" data-i18n="run"></button><p id="msg" class="note"></p></section>
<p class="note" data-i18n="limits"></p></div>
<script>
const I18N={
en:{title:"Observatory Scheduler",subtitle:"Telescope time for observatories and astronomy clubs: requests across the night window 18:00–06:00, allocated greedily by priority, with every conflict explained. Private and offline.",grid:"Night schedule grid",gridhint:"One row per telescope, 18:00 to 06:00. Click a block or a session to highlight it.",indicators:"Night indicators",sessions:"Sessions booked",rejectedcount:"Requests rejected",totalhours:"Total hours",utilization:"Window utilization",acceptedlist:"Booked sessions",rejectedlist:"Rejected requests",gaps:"Free gaps per telescope",try:"Schedule your night",tryhint:"Paste JSON like the example ({\\"requests\\":[...]}) with observer, target, telescope, start, end (HH:MM, may cross midnight) and priority 1–5, then schedule locally.",run:"Schedule",limits:"Honest limits: a local planner for the requests you provide. It does not check weather, twilight, target altitude or moon phase, and it does not replace your observatory's official booking rules.",conflict:"conflicts with",outside:"outside the night window 18:00–06:00",invalid:"end is not after start",free:"free",priority:"priority",hours:"h",ok:"Night scheduled.",err:"Invalid JSON or requests.",none:"None."},
pt:{title:"Agendador de Observatório",subtitle:"Tempo de telescópio para observatórios e clubes de astronomia: pedidos na janela noturna das 18:00 às 06:00, alocados de forma gulosa por prioridade, com cada conflito explicado. Privado e offline.",grid:"Grade da noite",gridhint:"Uma linha por telescópio, das 18:00 às 06:00. Clique num bloco ou numa sessão para destacá-la.",indicators:"Indicadores da noite",sessions:"Sessões agendadas",rejectedcount:"Pedidos rejeitados",totalhours:"Horas totais",utilization:"Uso da janela noturna",acceptedlist:"Sessões agendadas",rejectedlist:"Pedidos rejeitados",gaps:"Lacunas livres por telescópio",try:"Agende a sua noite",tryhint:"Cole JSON como o exemplo ({\\"requests\\":[...]}) com observer, target, telescope, start, end (HH:MM, pode cruzar a meia-noite) e priority 1–5, e agende localmente.",run:"Agendar",limits:"Limites honestos: um planejador local para os pedidos que você fornece. Não verifica clima, crepúsculo, altura do alvo nem fase da Lua, e não substitui as regras oficiais de reserva do seu observatório.",conflict:"conflita com",outside:"fora da janela noturna 18:00–06:00",invalid:"o fim não é depois do início",free:"livre",priority:"prioridade",hours:"h",ok:"Noite agendada.",err:"JSON ou pedidos inválidos.",none:"Nenhum."},
es:{title:"Programador de Observatorio",subtitle:"Tiempo de telescopio para observatorios y clubes de astronomía: solicitudes en la ventana nocturna de 18:00 a 06:00, asignadas de forma voraz por prioridad, con cada conflicto explicado. Privado y sin conexión.",grid:"Cuadrícula de la noche",gridhint:"Una fila por telescopio, de 18:00 a 06:00. Haz clic en un bloque o una sesión para resaltarla.",indicators:"Indicadores de la noche",sessions:"Sesiones reservadas",rejectedcount:"Solicitudes rechazadas",totalhours:"Horas totales",utilization:"Uso de la ventana nocturna",acceptedlist:"Sesiones reservadas",rejectedlist:"Solicitudes rechazadas",gaps:"Huecos libres por telescopio",try:"Programa tu noche",tryhint:"Pega JSON como el ejemplo ({\\"requests\\":[...]}) con observer, target, telescope, start, end (HH:MM, puede cruzar la medianoche) y priority 1–5, y programa localmente.",run:"Programar",limits:"Límites honestos: un planificador local para las solicitudes que aportas. No comprueba el clima, el crepúsculo, la altura del objetivo ni la fase lunar, y no sustituye las reglas oficiales de reserva de tu observatorio.",conflict:"entra en conflicto con",outside:"fuera de la ventana nocturna 18:00–06:00",invalid:"el fin no es posterior al inicio",free:"libre",priority:"prioridad",hours:"h",ok:"Noche programada.",err:"JSON o solicitudes no válidos.",none:"Ninguno."}};
let lang=localStorage.getItem("ara1470-lang")||"en"; if(!I18N[lang])lang="en";
let data=null,sel=-1;
function esc(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
function apply(){document.documentElement.lang=lang==="pt"?"pt-BR":lang;
 document.querySelectorAll("[data-i18n]").forEach(e=>e.textContent=I18N[lang][e.dataset.i18n]);
 document.querySelectorAll("[data-lang]").forEach(b=>b.classList.toggle("on",b.dataset.lang===lang));
 if(data)render();}
function render(){const d=data,t=I18N[lang];
 document.getElementById("k-acc").textContent=d.accepted_count;
 document.getElementById("k-rej").textContent=d.rejected_count;
 document.getElementById("k-hours").textContent=d.total_hours+" "+t.hours;
 document.getElementById("k-util").textContent=d.utilization_pct+"%";
 document.getElementById("rows").innerHTML=d.telescopes.map(name=>{
  const blocks=d.accepted.map((a,i)=>a.telescope!==name?"":
   '<button class="blk'+(i===sel?" sel":"")+'" data-i="'+i+'" style="left:'+(a.start_offset_min/7.2)+'%;width:'+Math.max(4,a.duration_min/7.2)+'%">'+esc(a.target)+'</button>').join("");
  return '<div class="row"><div class="name">'+esc(name)+'</div><div class="track">'+blocks+'</div></div>';}).join("");
 document.getElementById("accepted").innerHTML=d.accepted.length?d.accepted.map((a,i)=>
  '<div class="item'+(i===sel?" sel":"")+'" data-i="'+i+'"><strong>'+esc(a.start)+'–'+esc(a.end)+' · '+esc(a.target)+'</strong><span>'+esc(a.observer)+' · '+esc(a.telescope)+' · '+t.priority+' '+a.priority+'</span></div>').join(""):'<p class="note">'+t.none+'</p>';
 document.getElementById("rejected").innerHTML=d.rejected.length?d.rejected.map(r=>{
  let why=r.reason==="conflict"?t.conflict+" "+esc(r.conflicts_with.observer)+" ("+esc(r.conflicts_with.target)+" "+esc(r.conflicts_with.start)+"–"+esc(r.conflicts_with.end)+")":
   r.reason==="outside_night_window"?t.outside:t.invalid;
  return '<div class="item rej"><strong>'+esc(r.start)+'–'+esc(r.end)+' · '+esc(r.target)+'</strong><span>'+esc(r.observer)+' · '+esc(r.telescope)+' · '+why+'</span></div>';}).join(""):'<p class="note">'+t.none+'</p>';
 document.getElementById("gaplist").innerHTML=d.telescopes.map(name=>{
  const g=d.per_telescope[name].gaps.map(x=>x.start+"–"+x.end+" ("+x.minutes+" min "+t.free+")").join(" · ");
  return '<div class="item"><strong>'+esc(name)+'</strong><span>'+(g||t.none)+'</span></div>';}).join("");
 document.querySelectorAll("[data-i]").forEach(e=>e.onclick=()=>{sel=+e.dataset.i;render();});}
document.querySelectorAll("[data-lang]").forEach(b=>b.onclick=()=>{lang=b.dataset.lang;localStorage.setItem("ara1470-lang",lang);apply();});
document.getElementById("run").onclick=async()=>{try{const r=await fetch("/api/schedule",{method:"POST",headers:{"Content-Type":"application/json"},body:document.getElementById("input").value});
 if(!r.ok)throw 0; data=await r.json(); sel=-1; render(); document.getElementById("msg").textContent=I18N[lang].ok;}
 catch(e){document.getElementById("msg").textContent=I18N[lang].err;}};
fetch("/api/demo").then(r=>r.json()).then(d=>{data=d;apply();});
document.getElementById("input").value=JSON.stringify({requests:[{observer:"Ana Ribeiro",target:"M42 Orion Nebula",telescope:"Cassegrain 40cm",start:"20:00",end:"22:00",priority:5},{observer:"Diego Melo",target:"Omega Centauri",telescope:"Dobsonian 30cm",start:"23:30",end:"01:30",priority:5}]},null,2);
apply();
</script></body></html>
"""
