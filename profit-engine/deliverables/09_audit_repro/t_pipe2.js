// Re-verification: import via the app, then capture the APP'S OWN export (Export CSV button) instead of an inline copy.
window.confirm=()=>true;
const csv='name,src,amt,fun,stage,comm,at\n"Acme Paving",dealer,50000,NMEF,funded,2500,2026-12-01\n"Bob\'s Tow",x,30000,AFG,Approved,"1,500",2026-12-02\n"=HYPERLINK(""http://evil.example"",""click"")",x,1,y,Lead,0,2026-12-03\n"Bad Row",x,1.5k,y,Maybe,0,2026-12-03\n';
const dt=new DataTransfer(); dt.items.add(new File([csv],'p.csv',{type:'text/csv'})); $('p_file').files=dt.files;
$('p_file').dispatchEvent(new Event('change'));
let blob=null; const orig=URL.createObjectURL; URL.createObjectURL=b=>{blob=b; return orig.call(URL,b);};
HTMLAnchorElement.prototype.click=function(){};
setTimeout(async()=>{ $('p_csv').click(); const out=blob?await blob.text():'NO EXPORT';
  const pre=document.createElement('pre'); pre.id='OUT';
  pre.textContent='MSG: '+$('p_msg').innerText.replace(/\s+/g,' ').slice(0,300)+'\nKPI: '+$('p_kpi').innerText.replace(/\n/g,' / ')+'\nAPP EXPORT:\n'+out;
  document.body.appendChild(pre); localStorage.clear(); },700);
