/* BisView risikomåler. I BC kalder AL: CurrPage.Maaler.Render(JsonTekst).
   Knapper sender events tilbage: HentScore, VisOrdrer, Kontakt. */
(function(){
  const BAND=[[0,4.5,'g'],[4.5,11.5,'y'],[11.5,20,'r']];
  const TXT={g:'Lav risiko',y:'Middel risiko',r:'Høj risiko'};
  const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const band=s=>s<=4?'g':s<=11?'y':'r';
  const col={g:'#107c10',y:'#d6a100',r:'#c50f1f',n:'#c8c6c4'};
  function pt(v,r){const a=Math.PI*(1-v/20);return[100+r*Math.cos(a),100-r*Math.sin(a)]}
  function arc(a,b,r){const[x1,y1]=pt(a,r),[x2,y2]=pt(b,r);return`M${x1.toFixed(1)} ${y1.toFixed(1)}A${r} ${r} 0 0 1 ${x2.toFixed(1)} ${y2.toFixed(1)}`}
  function bue(s,b){
    const segs=BAND.map(([a,z,k])=>`<path d="${arc(a+.15,z-.15,78)}" stroke="${s==null?col.n:col[k]}" stroke-opacity="${s==null||k===b?1:.25}" stroke-width="16" fill="none" stroke-linecap="butt"/>`).join('');
    const ticks=[0,5,12,20].map(v=>{const[x,y]=pt(v,100);return`<text x="${x}" y="${y+4}" font-size="11" fill="#605e5c" text-anchor="middle">${v}</text>`}).join('');
    const [tx,ty]=s==null?[0,0]:pt(s,78);
    const thumb=s==null?'':`<circle class="th" cx="${tx.toFixed(1)}" cy="${ty.toFixed(1)}" r="11" fill="#fff" stroke="${col[b]}" stroke-width="5"/>`;
    return`<svg viewBox="-8 0 216 118" role="img" aria-label="${s==null?'Ingen score':'Score '+s+' af 20'}">${segs}${ticks}${thumb}
      <text class="num" x="100" y="96" text-anchor="middle">${s==null?'–':s}</text><text class="of" x="100" y="114" text-anchor="middle">af 20</text></svg>`;
  }
  function skala(s,b){
    const w=BAND.map(([a,z,k])=>`<span style="width:${(z-a)/20*100}%;background:${s==null?col.n:col[k]};opacity:${s==null||k===b?1:.3}"></span>`).join('');
    return`<div style="font-size:44px;font-weight:700;line-height:1">${s==null?'–':s}<span style="font-size:15px;color:#605e5c;font-weight:400"> / 20</span></div>
      <div class="bar">${w}${s==null?'':`<i class="pin" style="left:${s/20*100}%"></i>`}</div><div class="scale"><span>0 lav</span><span>5 middel</span><span>12 høj</span><span>20</span></div>`;
  }
  const MAX={egenkapital:5,underskud:4,soliditet:3,likviditet:4,branche:2,'kortfristet gæld':2,ledelsesskift:2};
  const KORT={egenkapital:'svag egenkapital',underskud:'underskud',soliditet:'lav soliditet',likviditet:'få likvide midler',branche:'soliditet under branchen','kortfristet gæld':'høj kortfristet gæld',ledelsesskift:'mange nye i ledelsen'};
  const nf=x=>x==null?'–':Number(x).toLocaleString('da-DK',{maximumFractionDigits:1});
  function tekst(k,n,svar){
    const sol=n['soliditetsgrad'],diff=n['over/under branchemedian'];
    if(k==='egenkapital')return sol!=null&&sol<0?`Negativ egenkapital (soliditet ${nf(sol)} %)`:`Lav egenkapital i forhold til bruttofortjenesten (${nf(n['egenkapital i % af bruttofortjeneste'])} %)`;
    if(k==='underskud')return`Underskud: resultatet er ${nf(n['afkastningsgrad'])} % af aktiverne`;
    if(k==='soliditet')return`Lav soliditet: ${nf(sol)} %`;
    if(k==='likviditet')return n['likviditetsgrad']==null?'Likviditeten kan ikke beregnes':`Få likvide midler: ${nf(n['likviditetsgrad'])} % af den kortfristede gæld`;
    if(k==='branche')return sol==null||diff==null?'Kan ikke sammenlignes med branchen':`Soliditet under branchens median (${nf(sol)} % mod ${nf(sol-diff)} %)`;
    if(k==='kortfristet gæld')return`Høj kortfristet gæld: ${nf(n['kortfristet gæld'])} % af aktiverne`;
    return`${svar['nye i ledelsen (3 år)']??'Flere'} nye personer i ledelsen de seneste 3 år`;
  }
  // Bygger forklaring ud fra API'ets svar (point + nøgletal), hvis den ikke er givet direkte
  function forbered(d){
    const svar=d.svar;
    if(!svar||d.faktorer)return d;
    if(svar.begrundelse&&!svar.point){d.knockout=String(svar.begrundelse).replace('Virksomhedens status er ','').replace('UNDERKONKURS','Under konkurs');d.faktorer=[];return d}
    const n=svar['nøgletal']||{};
    d.faktorer=Object.entries(svar.point||{}).map(([k,p])=>({k,point:p,max:MAX[k]||p,tekst:tekst(k,n,svar)})).sort((a,b)=>b.point-a.point);
    const top=d.faktorer.filter(x=>x.point>0).slice(0,2).map(x=>KORT[x.k]||x.k);
    d.resume=band(d.score)==='g'?'Solid økonomi uden væsentlige advarselstegn.':'Skyldes primært '+top.join(' og ')+'.';
    return d;
  }
  function render(root,d,on={},variant){
    d=forbered(d); variant=variant||d.variant||'bue';
    const s=d.status==='vurderet'?d.score:null, b=s==null?'n':band(s);
    const status={vurderet:'Vurderet',ikke_vurderet:'Ikke vurderet',mangler_cvr:'Mangler CVR',ikke_i_datasaet:'Ikke i datasæt'}[d.status];
    const logo=window.BisViewLogo?`<img class="logo" src="${esc(window.BisViewLogo)}" alt="OTARI BisView">`:'<b>OTARI BisView</b>';
    let h=`<div class="hd">${logo}</div><div class="tb"><span class="chip">${status}</span><span class="seg">${['bue','skala'].map(v=>`<button data-v="${v}" aria-pressed="${v===variant}">${v==='bue'?'Bue':'Skala'}</button>`).join('')}</span></div><div class="top">${variant==='skala'?skala(s,b):bue(s,b)}`;
    h+= s==null?`<div class="lbl n">${status}</div>`:`<div class="lbl ${b}">${TXT[b]}</div>`;
    if(d.knockout) h+=`<div class="ko">CVR-status: ${esc(d.knockout)}. Scoren er sat til 20.</div>`;
    else if(d.status==='mangler_cvr') h+=`<p class="sum">Tilføj et momsregistreringsnr. (CVR) på leverandørkortet for at få en risikoscore.</p>`;
    else if(d.status==='ikke_i_datasaet') h+=`<p class="sum">Der findes ingen regnskabsdata for dette CVR, så risikoen kan ikke vurderes.</p>`;
    else if(d.status==='ikke_vurderet') h+=`<p class="sum">Risikoen er ikke hentet endnu.</p>`;
    else h+=`<p class="sum">${esc(d.resume)}</p>`;
    h+=`</div>`;
    if(d.status==='ikke_vurderet') h+=`<button class="cta" data-e="HentScore">Hent risikoscore</button>`;
    // Rækkefølge: handling først (kontakt + ordrer), forklaringen kan foldes ud
    if(d.kontakt&&(b==='y'||b==='r')){
      const k=d.kontakt;
      h+=`<div class="sec"><div class="contact ${b}"><b>${b==='r'?'Kontakt leverandøren':'Overvej at følge op'}</b>${esc(k.navn||'Ingen kontaktperson')}${k.tlf?' · '+esc(k.tlf):''}${k.mail?'<br>'+esc(k.mail):''}</div>
        <button class="cta ${b==='r'?'r':''}" data-e="Kontakt">Kontakt leverandør</button></div>`;
    }
    if(d.ordrer) h+=`<div class="sec"><div class="row"><span>Åbne indkøbsordrer <span class="big">${d.ordrer.aabne}</span></span><button class="link" data-e="VisOrdrer">Vis ordrer</button></div><div class="meta">Seneste ordre ${esc(d.ordrer.seneste)}</div></div>`;
    if(s!=null&&!d.knockout){
      const f=d.faktorer.filter(x=>x.point>0);
      h+=`<details class="sec"${d.aaben?' open':''}><summary>Hvorfor ${s} point?</summary>`+(f.length?`<ul>${f.map(x=>`<li><span>${esc(x.tekst)}</span><span class="dots" style="--c:${col[b==='g'?'y':b]}" title="${x.point} af ${x.max} point">${Array.from({length:x.max},(_,i)=>`<i class="${i<x.point?'on':''}"></i>`).join('')}</span></li>`).join('')}</ul>`:`<p class="ok" style="margin:0">Ingen nøgletal giver anledning til bekymring.</p>`)+`</details>`;
    }
    if(s!=null) h+=`<div class="meta">${d.regnskab?'Regnskab til '+esc(d.regnskab)+' · ':''}Hentet ${esc(d.opdateret)} · Kilde: CVR/regnskaber</div>`;
    root.className='bv';root.innerHTML=h;
    root.querySelectorAll('[data-e]').forEach(el=>el.onclick=()=>on[el.dataset.e]&&on[el.dataset.e](d));
    root.querySelectorAll('[data-v]').forEach(el=>el.onclick=()=>{d.variant=el.dataset.v;render(root,d,on,el.dataset.v);on.VariantChanged&&on.VariantChanged(el.dataset.v)});
    const det=root.querySelector('details');if(det)det.ontoggle=()=>{d.aaben=det.open;on.Rendered&&on.Rendered(root)};
    on.Rendered&&on.Rendered(root);
  }
  window.BisViewGauge={render,band};
})();
