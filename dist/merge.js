const normalizeTitle = value => value.toLowerCase().normalize('NFKD').replace(/[^\p{L}\p{N}]/gu,'')
function samePaper(a,b){
  if(a.doi && b.doi) return a.doi.toLowerCase()===b.doi.toLowerCase()
  return normalizeTitle(a.title)===normalizeTitle(b.title)
}
function mergePortfolio(records, data, edits){
  for(const p of edits.papers){
    if(!records.some(row=>samePaper(row,p))) records.unshift({...p})
  }
  for(const fix of edits.counts){
    const p=records.find(row=>samePaper(row,fix))
    if(p) Object.assign(p,{citations:fix.value,source:'Google Scholar (manual)',checked:fix.date,url:data.scholar})
  }
  for(const kind of ['projects','activities']){
    for(const entry of edits[kind]){
      if(!data[kind].some(([name])=>normalizeTitle(name)===normalizeTitle(entry[0]))) data[kind].unshift(entry)
    }
  }
}
if(!document.getElementById('editor') && typeof changes!=='undefined') mergePortfolio(papers,profile,changes)
