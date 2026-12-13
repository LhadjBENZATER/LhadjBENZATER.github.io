const get=id=>document.getElementById(id), val=id=>String(get(id).value).trim()
const today=new Date().toLocaleDateString('sv-SE')
get('date').max=today
let draft=structuredClone(changes), records=[], historyStack=[]
function refresh(){
  records=structuredClone(papers)
  mergePortfolio(records,structuredClone(profile),draft)
  records.sort((a,b)=>b.year-a.year||a.title.localeCompare(b.title))
  filter()
  get('log').replaceChildren()
  for(const {message} of historyStack){
    const li=document.createElement('li')
    li.textContent=message
    get('log').append(li)
  }
  get('undo').disabled=get('download').disabled=!historyStack.length
}
function selected(){return records[val('paper')]}
function filter(){
  const list=get('paper'),q=val('search').toLowerCase()
  list.replaceChildren()
  records.forEach((p,i)=>{
    if([p.title,p.authors,p.doi,p.year].join(' ').toLowerCase().includes(q)) list.add(new Option(p.year+' · '+p.title,i))
  })
  display()
}
function display(){
  const p=selected(), fix=p&&draft.counts.find(x=>samePaper(x,p))
  get('info').textContent=p?p.title+' — '+(p.citations??'No')+' Scholar citations'+(fix?' (pinned)': ' (automatic)')+(p.checked?' · '+p.checked:''):'No matching publications.'
  if(val('action')==='counts'){
    get('count').value=fix?.value??''
    get('date').value=fix?.date||today
    get('clear').disabled=!fix
    get('save').disabled=!p
  }
}
function mode(){
  const kind=val('action'), editing=kind==='counts', adding=kind==='papers'
  get('newItem').hidden=editing
  get('lookup').hidden=get('clear').hidden=!editing
  get('metrics').hidden=!editing&&!adding
  get('metadata').hidden=!adding
  get('details').hidden=adding
  for(const id of ['title','authors','venue','year','description','count','date']){
    const field=get(id)
    field.disabled=!!field.closest('[hidden]')
    field.required=!field.disabled&&!['count','date'].includes(id)
  }
  get('save').disabled=false
  get('notice').textContent=''
  get('count').value=''
  get('date').value=today
  display()
}
get('search').oninput=filter
get('paper').onchange=display
get('action').onchange=mode
get('clear').onclick=()=>{get('count').value='';get('date').value=today;get('editor').requestSubmit()}
get('editor').onsubmit=e=>{
  e.preventDefault()
  const kind=val('action'), title=val('title'), next=structuredClone(draft)
  const note=text=>get('notice').textContent=text
  let p=selected(),message
  if(kind!=='counts'&&!normalizeTitle(title))return note('Enter a title.')
  if(kind==='papers'){
    const doi=val('doi').replace(/^https?:\/\/(dx\.)?doi\.org\//i,'')
    if(doi&&!/^10\.\d{4,9}\/\S+$/.test(doi))return note('Check the DOI format.')
    if(!val('authors')||!val('venue'))return note('Enter the authors and venue.')
    p={title,authors:val('authors'),venue:val('venue'),year:+val('year'),type:val('type'),doi,citations:null,source:'',checked:''}
    if(records.some(row=>samePaper(p,row)))return note('Already listed. Select Edit to change its count.')
    next.papers.push(p)
    message='Add publication · '+title
  }
  if(kind==='papers'||kind==='counts'){
    if(!p)return note('Choose a publication.')
    const prior=next.counts.find(x=>samePaper(x,p))
    next.counts=next.counts.filter(x=>!samePaper(x,p))
    if(val('count')!==''){
      if(!val('date'))return note('Enter the date you checked Scholar.')
      next.counts.push({title:p.title,doi:p.doi,value:+val('count'),date:val('date')})
      message=(message||p.title)+' · Pin at '+val('count')+' on '+val('date')
    }else if(kind==='counts'){
      if(!prior)return note('Already automatic. Enter a count to pin it.')
      message=p.title+' · Restore automatic updates'
    }
  }else{
    if(!val('description'))return note('Enter a description.')
    if([...profile[kind],...next[kind]].some(([t])=>normalizeTitle(t)===normalizeTitle(title)))return note('This title is already listed.')
    next[kind].push([title,val('description')])
    message=(kind==='projects'?'Add project':'Add activity')+' · '+title
  }
  historyStack.push({draft,message})
  draft=next
  if(kind!=='counts'){
    for(const id of ['title','authors','venue','year','doi','description','count'])get(id).value=''
    get('date').value=today
  }
  refresh()
  if(kind==='counts'){get('paper').value=records.findIndex(row=>samePaper(row,p));display()}
  note('Draft updated. Review your changes below.')
}
get('undo').onclick=()=>{draft=historyStack.pop().draft;refresh();get('notice').textContent='Last change undone.'}
get('download').onclick=()=>{
  const a=document.createElement('a')
  a.href=URL.createObjectURL(new Blob(['const changes = '+JSON.stringify(draft,null,2)+'\n'],{type:'text/javascript'}))
  a.download='changes.js'
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),30000)
}
refresh()
mode()
