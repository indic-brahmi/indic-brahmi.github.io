// Exercise filters, cross-links, page rendering and CSV creation offline with Node.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const assert=require('node:assert/strict');
const root=path.join(__dirname,'..');
const html=fs.readFileSync(path.join(root,'India-Languages.html'),'utf8');
const content=html.match(/<script type="application\/json" id="content">([\s\S]*?)<\/script>/)[1];
const payload=JSON.parse(content);
const blocks=[...html.matchAll(/@font-face\{font-family:"index-(\w+)";src:url\(data:font\/(\w+);base64,([a-zA-Z0-9+/=]+)\)/g)];
assert.equal(blocks.length,46);
const orig=fs.readdirSync(path.join(root,'research','native')).map(x=>fs.readFileSync(path.join(root,'research','native',x)));
for(const [,code,ext,b64] of blocks){
  const row=payload.scripts.find(r=>r.sc===code);
  const bytes=Buffer.from(b64,'base64');
  assert(row.sample);
  if(ext==='woff2')assert.deepEqual(bytes,fs.readFileSync(path.join(root,'fonts',row.fonts[0]+'.woff2')));
  else assert(orig.some(t=>t.equals(bytes)));
}
const el=()=>({textContent:'',innerHTML:'',value:'',listeners:{},dataset:{},addEventListener(k,f){this.listeners[k]=f;},scrollIntoView(){},setAttribute(k,v){this[k]=v;}});
const nodes=Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],el()]));
nodes.content.textContent=content;
const tabs=[...html.matchAll(/data-tab="(\w+)"/g)].map(x=>({...el(),dataset:{tab:x[1]}}));
const document={getElementById:i=>nodes[i],querySelectorAll:q=>tabs};
const env=vm.createContext({document,assert,console});
vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],env);
vm.runInContext("assert.equal(document.querySelectorAll('[data-tab]').length,Object.keys(dataSets).length);",env);
for(const tab of tabs){
 vm.runInContext("select('"+tab.dataset.tab+"');",env);
 vm.runInContext([
  "for (const [k] of dataSets[mode].options){",
  " $('filter').value=k;page=0;draw();assert(hits.length>0,mode+' / '+k);",
  " assert.equal(csvText().split('\\r\\n').length,hits.length+2);",
  " for(const r of hits){assert.equal(dataSets[mode].csv(r).length,dataSets[mode].cols.length);}",
  " for(let i=0;i<Math.ceil(hits.length/size);i++){page=i;draw();assert(!$('rows').innerHTML.includes('undefined'));assert($('rows').innerHTML.includes('<td'));}",
  "}"].join('\n'),env);
}
vm.runInContext([
 "for(const [m,f,n] of [['review','all',45],['sppel','all',117],['language','living',452],['language','risk',259],['language','missing',95],['language','all',557],['script','all',76],['census','B',99],['census','all',121],['mother','all',270],['sources','primers',127],['sources','released',119],['sources','archive',76]]){",
 " select(m);$('filter').value=f;draw();assert.equal(hits.length,n);}",
 "select('language','tcy');assert.equal(hits.length,1);assert.equal(hits[0].codes.join(''),'Tutg');assert.equal(hits[0].fonts[0],'Tigalari-Brahmi');",
 "select('script','Tutg');assert.equal(hits.length,1);assert.equal(hits[0].sample,'𑀓𑀺');",
 "select('census','B93');assert.equal(hits.length,1);assert.equal(hits[0].count,1846427);",
 "select('mother','Tulu');assert.equal(hits[0].count,1841963);",
 "select('mother','Chakma');assert.equal(hits[0].parent,'Bengali');",
 "select('review');$('query').value='Kodava';$('query').listeners.input();assert.equal(hits[0].iso,'kfa');assert(hits[0].fonts.includes('Kodava-Brahmi'));",
 "select('census');$('query').value='Bhumij';$('query').listeners.input();assert.equal(hits[0].scripts.join(''),'Onao');",
 "select('review');$('query').value='nonexistentvalue';$('query').listeners.input();assert.equal(hits.length,0);",
 "$('reset').listeners.click();assert.equal(hits.length,45);$('next').listeners.click();assert.equal(page,1);"
].join('\n'),env);
console.log('Directory passed. All 46 embedded fonts match. Node checked all seven collections, filters, pagination, search, cross-links and CSV generation with stub elements.');
