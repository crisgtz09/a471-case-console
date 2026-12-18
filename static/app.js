const list=document.querySelector("#cases"), status=document.querySelector("#status");
async function request(path,body){
 const r=await fetch(path,body===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
 if(!r.ok)throw new Error("Request failed: "+r.status);
 return r.json();
}
async function refresh(){
 const data=await request("/api/cases");
 list.replaceChildren();
 if(!data.length){list.textContent="No cases yet.";return;}
 for(const c of data){
  const row=document.createElement("article"), title=document.createElement("strong"), select=document.createElement("select");
  title.textContent="#"+c.id+" — "+c.title;
  select.setAttribute("aria-label","State of case "+c.id);
  for(const s of ["new","review","closed"]){
   const option=document.createElement("option");option.value=s;option.textContent=s;option.selected=c.state===s;select.append(option);
  }
  select.addEventListener("change",async()=>{try{await request("/api/cases/"+c.id,{state:select.value});status.textContent="Case updated.";await refresh();}catch(e){status.textContent=e.message;}});
  row.append(title,select);list.append(row);
 }
}
document.querySelector("#create").addEventListener("submit",async e=>{e.preventDefault();const field=document.querySelector("#title");try{await request("/api/cases",{title:field.value});field.value="";status.textContent="Case created.";await refresh();}catch(e){status.textContent=e.message;}});
refresh().catch(e=>{status.textContent=e.message;});
