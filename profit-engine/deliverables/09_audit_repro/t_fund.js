const out=[];
for (const st of ['HI','AK','IL','MO','IN']) { $('f_st').value=st; fund();
  const rows=[...document.querySelectorAll('#f_tbl tr')].slice(1).filter(tr=>/Maxim|Quality Equipment|C\.H\. Brown|Universal Finance|Y\.E\.S/.test(tr.textContent));
  out.push(st+': '+rows.map(tr=>tr.cells[0].textContent.slice(0,14)+'='+tr.cells[7].textContent).join(' | ')); }
$('f_st').value=''; $('f_eq').value='medical'; fund();
out.push('eq=medical: '+[...document.querySelectorAll('#f_tbl tr')].slice(1).filter(tr=>/TimePayment|Pawnee|4 Hour/.test(tr.textContent)).map(tr=>tr.cells[0].textContent.slice(0,14)+'='+tr.cells[6].textContent).join(' | '));
const pre=document.createElement('pre'); pre.id='OUT'; pre.textContent=out.join('\n'); document.body.appendChild(pre);
