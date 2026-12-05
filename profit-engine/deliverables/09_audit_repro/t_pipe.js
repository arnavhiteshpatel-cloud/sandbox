window.confirm=()=>true;
const csv='name,src,amt,fun,stage,comm,at\n"Acme Paving",dealer,50000,NMEF,funded,2500,2026-12-01\n"Bob\'s Tow",x,30000,AFG,Approved,"1,500",2026-12-02\n"=HYPERLINK(""http://evil.example"",""click"")",x,1,y,Lead,0,2026-12-03\n';
const dt=new DataTransfer(); dt.items.add(new File([csv],'p.csv',{type:'text/csv'})); $('p_file').files=dt.files;
$('p_file').dispatchEvent(new Event('change'));
setTimeout(()=>{ const pre=document.createElement('pre'); pre.id='OUT';
  // reproduce the exporter exactly
  const q = v => '"' + String(v).replace(/"/g, '""') + '"';
  const exp=[COLS.join(','), ...P().map(x => COLS.map(k => q(x[k])).join(','))].join('\n');
  pre.textContent='KPI: '+$('p_kpi').innerText.replace(/\n/g,' / ')+'\nSTORED: '+localStorage.getItem('atlas_pipeline')+'\nEXPORT:\n'+exp;
  document.body.appendChild(pre); localStorage.clear(); },500);
