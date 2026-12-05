// runs after app script; simulate a reload with corrupted storage by calling pipe() after corrupting
localStorage.setItem('atlas_pipeline','{not json'); let msg='ok'; try { pipe(); } catch(e) { msg='pipe() threw: '+e.message; }
localStorage.clear(); const pre=document.createElement('pre'); pre.id='OUT'; pre.textContent=msg; document.body.appendChild(pre);
