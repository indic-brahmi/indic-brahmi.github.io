// DOM integration tests. Node 22.22 and jsdom 29.1.1. Only the system
// clipboard, download prompt, viewport scrolling and OS shortcuts are mocked.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {JSDOM,VirtualConsole}=require('jsdom');
const read=file=>fs.readFileSync(path.join(__dirname,'..',file),'utf8');
const source=read('index.html');
const fonts=Object.keys(JSON.parse(read('families.json')));
const ki='𑀓𑀺', lipi='𑀮𑀺𑀧𑀺', ma='Malayalam-Brahmi', ta='Tamil-Brahmi', na='Nagari-Brahmi';
const errors=[];
const specialKeys='ā ī ū ē ō ṅ ñ ṭ ḍ ṇ ś ṣ ḷ ḻ ṟ ṉ ṁ ḥ m̃ r̥ r̥̄ l̥ l̥̄'.split(' ');
function start(html=source,url='https://indic-brahmi.github.io/') {
  let clipboard={},saved=null;
  const vc=new VirtualConsole();
  vc.on('jsdomError',err=>errors.push(err.message));
  const dom=new JSDOM(html,{
    url,runScripts:'dangerously',pretendToBeVisual:true,virtualConsole:vc,
    beforeParse(w) {
      w.HTMLElement.prototype.scrollIntoView=()=>{};
      w.HTMLAnchorElement.prototype.click=function(){assert.equal(this.download,'Indic-Brahmi-Document.html');};
      w.URL.createObjectURL=blob=>{saved=blob;return 'blob:testing';};
      w.URL.revokeObjectURL=()=>{};
      Object.defineProperty(w.navigator,'platform',{value:'MacIntel'});
      w.Blob=Blob;
      w.ClipboardItem=class {constructor(data){this.data=data;}};
      Object.defineProperty(w.navigator,'clipboard',{value:{
        async write(items){
          assert.equal(items.length,1);
          clipboard={};
          for (const [type,blob] of Object.entries(items[0].data)) clipboard[type]=await blob.text();
        }
      }});
    }
  });
  const w=dom.window, doc=w.document, el=id=>doc.getElementById(id);
  for (const link of doc.querySelectorAll('header nav a[href^="#"]')) {
    assert.equal(link.href,url.split('#')[0]+link.hash);
    assert(el(link.hash.slice(1)));
  }
  const paper=el('paper'), sel=doc.getSelection();
  function event(node,type,props={}) {
    const ev=new w.Event(type,{bubbles:true,cancelable:true});
    Object.assign(ev,props);node.dispatchEvent(ev);return ev;
  }
  function click(id) { const node=el(id); node.focus();node.click(); }
  function set(id,value) {
    const control=el(id);
    control.focus();
    control.value=value;
    event(control,'change');
  }
  function point(i){
    for(const element of paper.querySelectorAll('span')){
      const n=element.firstChild;
      if(i<=n.length) return [n,i];
      i-=n.length;
    }
    assert.equal(i,0);
    return [paper,paper.childNodes.length];
  }
  function select(a,b=a){
    paper.focus();
    const r=doc.createRange();
    r.setStart(...point(a));r.setEnd(...point(b));
    sel.removeAllRanges();sel.addRange(r);
    event(doc,'selectionchange');
  }
  function copy(node=paper,type='copy') {
    clipboard={};
    const clipboardData={setData:(k,v)=>{clipboard[k]=v;}};
    assert(event(node,type,{clipboardData}).defaultPrevented);
    return clipboard;
  }
  function paste(values) {
    paper.focus();
    const clipboardData={getData:k=>values[k]||''};
    assert(event(paper,'paste',{clipboardData}).defaultPrevented);
  }
  function input(data,type='insertText'){
    paper.focus();
    assert(event(paper,'beforeinput',{inputType:type,data}).defaultPrevented);
  }
  function runs(){
    return [...paper.querySelectorAll('span')].map(s=>[s.style.fontFamily.split(',')[0].replaceAll('"',''),s.textContent]);
  }
  function word(font){
    set('family',font);
    el('raw').value=ki;
    event(el('raw'),'input');
    el('raw').focus();el('raw').select();
    return copy(el('raw'));
  }
  function key(key,flags={}){return event(paper,'keydown',{key,metaKey:true,...flags});}
  async function tick(){await new Promise(done=>setImmediate(done));}
  assert.deepEqual(errors,[]);
  assert.equal(el('docFont').options.length,fonts.length+1);
  function search(id,query) {
    const field=el(id+'Search');
    event(field,'pointerdown');
    field.focus();
    field.click();
    field.value=query;
    event(field,'input');
    assert.equal(field.getAttribute('aria-expanded'),'true');
    return Array.from(el(field.getAttribute('aria-controls')).children,row=>row.getAttribute('aria-label'));
  }
  return {w,doc,el,sel,paper,select,copy,paste,input,set,event,click,runs,word,key,tick,search,
      get clipboard(){return clipboard;},get saved(){return saved;}};
}
function testAbout() {
  const about=read('about.html');
  const exampleFonts=['Brahmi',ma,na,ta,'Kannada-Brahmi'];
  const payloads=[...about.matchAll(/@font-face\s*\{\s*font-family: '([^']+)';[^}]*?base64,([A-Za-z0-9+/=]+)\)/g)];
  assert.deepEqual(payloads.map(m=>m[1]),exampleFonts);
  for (const [,name,data] of payloads) {
    assert(Buffer.from(data,'base64').equals(fs.readFileSync(path.join(__dirname,'..','fonts',name+'.woff2'))));
  }
  for (const base of ['https://indic-brahmi.github.io/','https://example.github.io/indic-brahmi/','file:///offline/']) {
    const site=new JSDOM(source,{url:base.startsWith('file:') ? base+'index.html' : base});
    const home=site.window.document;
    const nav=[...home.querySelectorAll('header nav a')];
    assert.deepEqual(nav.map(a=>a.textContent),['Editor','All 34 fonts','About','Contact']);
    const contact='https://rahul.gopinath.org';
    assert.deepEqual(nav.map(a=>a.getAttribute('href')),['#document','#compare','about.html',contact]);
    assert(!home.getElementById('about'));
    const link=nav[2];
    assert.equal(link.href,base+'about.html');
    assert.equal(link.target,'_blank');
    assert(link.relList.contains('noopener'));
    const page=new JSDOM(about,{url:link.href});
    const doc=page.window.document;
    for (const view of [home,doc]) {
      const link=view.querySelector('header nav a:last-child');
      assert.equal(link.textContent,'Contact');
      assert.equal(link.getAttribute('href'),contact);
      assert.equal(link.target,'_blank');
      assert(link.relList.contains('noopener'));
    }
    assert.equal(doc.title,'About Indic Brahmi');
    assert.equal(doc.querySelector('nav [aria-current="page"]').href,link.href);
    const samples=[...doc.querySelectorAll('.samples span')];
    assert.deepEqual(samples.map(s=>page.window.getComputedStyle(s).fontFamily.split(',')[0].replace(/["']/g,'')),exampleFonts);
    assert(samples.every(s=>s.textContent===ki && s.lang==='und-Brah'));
    for (const a of doc.querySelectorAll('a[href]')) {
      if (a.href===link.href || a.getAttribute('href')===contact) continue;
      assert.equal(a.href.split('#')[0],base+'index.html');
      if (a.hash) assert(home.getElementById(a.hash.slice(1)),a.href);
    }
    site.window.close();
    page.window.close();
  }
  console.log('About passed. Verified the separate page, its five embedded fonts, Contact links and links in both directions at the site root, on a project subpath and offline.');
}
async function testSymbolShortcuts() {
  const app=start();
  const {w,el,event,click,set,select,input,paste,runs,tick}=app;
  const field=el('latin'), raw=el('raw'), symbol='࿗';
  const shri='𑀰𑁆𑀭𑀻\u200d';
  const codes=[':aum:',':om:',':swastika:'];
  function type(node,value,caret=value.length) {
    node.focus();
    node.value=value;
    node.setSelectionRange(caret,caret);
    event(node,'input');
  }
  for (const mode of ['useISO','useITRANS','useUnicode']) {
    click(mode);
    for (const code of codes) {
      type(field,code.slice(0,-1));
      assert.notEqual(raw.value,symbol);
      assert(el('related').querySelector('button[data-code="'+code+'"]'));
      type(field,code);
      assert.equal(field.value,symbol);
      assert.equal(raw.value,symbol);
      assert.equal(field.selectionStart,symbol.length);
      assert.equal(field.selectionEnd,symbol.length);
      assert(el('relatedRow').hidden);
    }
    type(field,':sr');
    const option=el('related').querySelector('button[data-code=":sri:"]');
    assert.equal(option.firstElementChild.textContent,shri);
    option.click();
    assert.equal(raw.value,shri);
    type(field,':SRI::om::sri:');
    assert.equal(raw.value,shri+symbol+shri);
    assert.equal(field.selectionStart,field.value.length);
    type(field,'💡 :sw');
    el('related').querySelector('button[data-code=":swastika:"]').click();
    assert.equal(field.value,'💡 '+symbol);
    type(field,'💡 :OM::aum:\n:swastika:!', '💡 :OM::aum:'.length);
    assert.equal(field.value,'💡 '+symbol.repeat(2)+'\n'+symbol+'!');
    assert.equal(field.selectionStart,5);
    assert.equal(field.selectionEnd,5);
  }
  type(field,':unknown: om aum swastika');
  assert.equal(raw.value,field.value);
  event(field,'compositionstart');
  type(field,':aum:');
  assert.equal(field.value,':aum:');
  event(field,'compositionend');
  assert.equal(raw.value,symbol);
  click('useISO');
  type(field,'ōṁ a:i r::');
  assert.equal(raw.value,'𑀑𑀁 𑀅𑀇 𑀭𑁰');
  set('family',ma);
  type(raw,':sri:');
  assert.equal(raw.value,shri);
  assert.equal(field.value,':sri:');
  click('copy');await tick();
  assert.equal(app.clipboard['text/plain'],shri);
  click('copyNative');await tick();
  assert.equal(app.clipboard['text/plain'],'ശ്രീ');
  set('family',na);
  assert.equal(raw.value,shri);
  click('copyNative');await tick();
  assert.equal(app.clipboard['text/plain'],'श्री');
  set('family',ma);
  click('useUnicode');
  assert.equal(field.value,'ശ്രീ');
  type(field,'ശ്രീമതി');
  assert.equal(raw.value,shri+'𑀫𑀢𑀺');
  click('useISO');
  type(raw,':swastika:');
  assert.equal(raw.value,symbol);
  assert([...app.doc.querySelectorAll('.print')].every(cell=>cell.textContent===symbol));
  const local={[na]:'ॐ',[ta]:'ௐ','Gujarati-Brahmi':'ૐ','Grandhi-Brahmi':'𑍐',
    'Tibetan-Brahmi':'ༀ','Tirhuta-Brahmi':'𑓇','Gunjala-Gondi-Brahmi':'𑶘','Warang-Citi-Brahmi':'𑣿'};
  for (const name of fonts) {
    set('family',name);
    assert.equal(raw.value,symbol);
    click('copy');await tick();
    assert.equal(app.clipboard['text/plain'],symbol);
    if (name==='Kodava-Brahmi') continue;
    click('copyNative');await tick();
    assert.equal(app.clipboard['text/plain'],local[name] || symbol,name);
  }
  click('useUnicode');
  type(field,Object.values(local).join(''));
  assert.equal(raw.value,symbol.repeat(8));
  select(0);
  set('docFont',ta);
  for (const c of ':aum:') input(c);
  assert.deepEqual(runs(),[[ta,symbol]]);
  click('undo');
  assert.equal(app.paper.textContent,':aum');
  click('redo');
  assert.equal(app.paper.textContent,symbol);
  paste({'text/plain':' :om: :swastika:'});
  assert.equal(app.paper.textContent,[symbol,symbol,symbol].join(' '));
  click('copyDocUnicode');await tick();
  assert.equal(app.clipboard['text/plain'],'ௐ ௐ ௐ');
  set('docFont',ma);
  for (const c of ':sri:') input(c);
  assert.equal(runs().at(-1)[1],shri);
  click('undo');
  assert(app.paper.textContent.endsWith(':sri'));
  click('redo');
  paste({'text/plain':' :sri:'});
  assert(app.paper.textContent.endsWith(shri+' '+shri));
  click('copyDocUnicode');await tick();
  assert(app.clipboard['text/plain'].endsWith('ശ്രീ ശ്രീ'));
  click('saveDoc');
  const reopened=start(await app.saved.text(),'file:///offline/symbols.html');
  assert.deepEqual(reopened.runs(),runs());
  reopened.w.close();
  w.close();
  assert.deepEqual(errors,[]);
  console.log('Symbol aliases passed in all input modes, preview, suggestions, composition, rich text, paste and undo.');
}
async function testBookmarks() {
  const base='https://example.github.io/indic-brahmi/?test=1';
  const app=start(source,base);
  const {doc,w,el,event,set,click,search,runs}=app;
  const methods=['ISO','ITRANS','Unicode'];
  function navigate(window,action) {
    return new Promise((resolve,reject)=>{
      const timeout=setTimeout(()=>reject(Error('No hashchange at '+window.location.href)),3000);
      window.addEventListener('hashchange',()=>{clearTimeout(timeout);resolve();},{once:true});
      action();
    });
  }
  function check(view,font,method) {
    assert.equal(view.el('family').value,font);
    assert.equal(view.el('familySearch').value,font);
    assert.equal(view.el('raw').style.fontFamily,'"'+font+'", serif');
    assert.deepEqual(Array.from(view.doc.querySelectorAll('.schemes [aria-pressed=true]'),b=>b.id),['use'+method]);
  }
  assert.equal(w.location.href,base);
  search('family','mlym');
  assert.equal(w.location.href,base);
  const field=el('familySearch');
  event(field,'keydown',{key:'Enter'});
  assert.equal(w.location.href,base+'#Malayalam-Brahmi/ISO');
  click('useITRANS');
  assert.equal(w.location.href,base+'#Malayalam-Brahmi/ITRANS');
  click('insert');
  const draft=runs();
  const reader=start(source,'file:///offline/index.html#Malayalam-Brahmi/Unicode');
  check(reader,ma,'Unicode');
  assert.equal(reader.el('latin').value,'കി');
  assert.equal(reader.doc.activeElement,reader.doc.body);
  reader.click('useISO');
  assert.equal(reader.w.location.hash,'#Malayalam-Brahmi/ISO');
  for (const font of fonts) {
    set('family',font);
    for (const method of methods) {
      click('use'+method);
      const hash='#'+font+'/'+method;
      assert.equal(w.location.href,base+hash);
      check(app,font,method);
      await navigate(reader.w,()=>{reader.w.location.hash=hash;});
      check(reader,font,method);
      assert.equal(reader.el('raw').value,ki);
    }
  }
  assert.equal(w.history.length,1);
  reader.w.close();
  set('family',ma);
  assert(el('previewHead').contains(el('clearPreview')));
  assert.equal(el('clearPreview').textContent,'Clear');
  for (const method of methods) {
    click('use'+method);
    const address=w.location.href;
    el('latin').value=method==='Unicode' ? 'മലയാളം\nകി' : 'lipi\nki';
    event(el('latin'),'input');
    assert(el('raw').value.length && !el('clearPreview').disabled);
    click('clearPreview');
    assert.equal(doc.activeElement,el('raw'));
    assert.equal(el('raw').value,'');
    assert.equal(el('latin').value,'');
    assert([...doc.querySelectorAll('#grid .print')].every(node=>node.textContent===''));
    for (const id of ['clearPreview','clearLatin','copy','copyNative','insert']) assert(el(id).disabled,id);
    el('raw').value=lipi;
    event(el('raw'),'input');
    assert(!el('clearPreview').disabled);
    click('clearLatin');
    assert.equal(doc.activeElement,el('latin'));
    assert.equal(el('raw').value,'');
    assert.equal(el('latin').value,'');
    assert.equal(w.location.href,address);
    check(app,ma,method);
    assert.deepEqual(runs(),draft);
  }
  el('latin').value='മഴ';
  event(el('latin'),'input');
  const before=el('raw').value;
  const anchor=doc.querySelector('header a[href="#compare"]');
  await navigate(w,()=>anchor.dispatchEvent(new w.MouseEvent('click',{bubbles:true,cancelable:true})));
  assert.equal(w.location.hash,'#Malayalam-Brahmi/Unicode/compare');
  assert.equal(anchor.getAttribute('aria-current'),'location');
  await navigate(w,()=>w.history.back());
  assert.equal(w.location.hash,'#Malayalam-Brahmi/Unicode');
  await navigate(w,()=>w.history.forward());
  assert.equal(w.location.hash,'#Malayalam-Brahmi/Unicode/compare');
  assert.equal(el('latin').value,'മഴ');
  assert.equal(el('raw').value,before);
  assert.deepEqual(runs(),draft);
  for (const bad of ['Unknown/ISO','Tamil-Brahmi/bad','%XX/ITRANS','Brahmi/Unicode/no','Brahmi/constructor']) {
    await navigate(w,()=>{w.location.hash=bad;});
    check(app,ma,'Unicode');
    assert.equal(el('raw').value,before);
  }
  w.close();
  const bookmarked=start(source,base+'#Malayalam-Brahmi/ITRANS/document');
  check(bookmarked,ma,'ITRANS');
  assert.equal(bookmarked.doc.querySelector('header nav [aria-current]').hash,'#document');
  bookmarked.el('latin').value='shrii';
  bookmarked.event(bookmarked.el('latin'),'input');
  assert.equal(bookmarked.el('raw').value,'𑀰𑁆𑀭𑀻');
  bookmarked.w.close();
  const legacy=start(source,base+'#compare');
  assert.equal(legacy.w.location.hash,'#compare');
  assert.equal(legacy.doc.querySelector('header nav [aria-current]').hash,'#compare');
  legacy.w.close();
  assert.deepEqual(errors,[]);
  console.log('Bookmarks passed. Verified all 102 font and method combinations, URL privacy, history, section links, invalid fragments, direct and offline loads, and both Clear controls in jsdom.');
}
async function testMultiline() {
  const app=start(source,'https://example.github.io/indic-brahmi/');
  const {doc,w,el,click,event,set,paper}=app;
  const latin=el('latin'),raw=el('raw');
  const bodySize=w.getComputedStyle(doc.body).fontSize;
  assert.equal(bodySize,'16px');
  assert(raw.compareDocumentPosition(latin) & w.Node.DOCUMENT_POSITION_FOLLOWING);
  for (const field of [raw,latin]) {
    assert.equal(field.rows,4);
    assert.equal(field.wrap,'soft');
    assert.equal(w.getComputedStyle(field).resize,'vertical');
    assert.equal(w.getComputedStyle(field).fontSize,bodySize);
  }
  latin.focus();
  assert(!event(latin,'keydown',{key:'Enter'}).defaultPrevented);
  latin.value='ki\n';
  event(latin,'input',{inputType:'insertLineBreak'});
  assert.equal(raw.value,ki+'\n');
  const lines=['ki','maḻa','','lipi','ki','ki'];
  const output=[ki,'𑀫𑀵','',lipi,ki,ki];
  latin.value=lines.join('\r\n');
  event(latin,'input',{inputType:'insertFromPaste'});
  assert.equal(raw.value,output.join('\n'));
  assert.equal(raw.rows,6);
  assert.equal(latin.rows,6);
  const passage=lines.join('\n')+'\n\n'+('ki '.repeat(45)+'\n').repeat(8);
  const expected=output.join('\n')+'\n\n'+((ki+' ').repeat(45)+'\n').repeat(8);
  latin.value=passage;
  event(latin,'input',{inputType:'insertFromPaste'});
  assert.equal(raw.rows,8);
  assert.equal(latin.rows,8);
  assert.equal(raw.value,expected);
  assert([...doc.querySelectorAll('.print')].every(n=>n.textContent===expected));
  click('useITRANS');
  assert.equal(latin.value,passage.replace('maḻa','mazha'));
  event(latin,'input');
  assert.equal(raw.value,expected);
  set('family',ma);
  assert.equal(w.getComputedStyle(raw).fontSize,bodySize);
  assert.equal(w.getComputedStyle(latin).fontSize,bodySize);
  assert.equal(raw.style.fontSize,'');
  assert.equal(raw.value,expected);
  click('copy');await app.tick();
  assert.equal(app.clipboard['text/plain'],expected);
  assert.equal(app.clipboard['text/html'].split('<br>').length,expected.split('\n').length);
  click('insert');
  assert.equal(paper.textContent,expected);
  click('useISO');
  assert.equal(latin.value,passage);
  raw.value=ki+'\n\n'+lipi+'\n';
  event(raw,'input');
  assert.equal(latin.value,'ki\n\nlipi\n');
  click('useUnicode');
  latin.value='കി\n\nലിപി\nകി\nമഴ';
  event(latin,'input');
  assert.equal(latin.rows,5);
  assert.equal(raw.value,ki+'\n\n'+lipi+'\n'+ki+'\n𑀫𑀵');
  click('useISO');
  assert.equal(latin.value,'ki\n\nlipi\nki\nmaḻa');
  assert.equal(raw.rows,5);
  click('clearLatin');
  assert.equal(latin.rows,4);
  assert.equal(raw.rows,4);
  assert.equal(paper.textContent,expected);
  // jsdom has no layout engine, so provide different scroll ranges here.
  Object.defineProperties(latin,{clientHeight:{value:100},scrollHeight:{value:400}});
  Object.defineProperties(raw,{clientHeight:{value:100},scrollHeight:{value:500}});
  latin.scrollTop=150;
  event(latin,'scroll');
  assert.equal(raw.scrollTop,200);
  w.close();
  assert.deepEqual(errors,[]);
  console.log('Multiline tests passed. Preview order, computed body font size, visible rows, line breaks, blank lines, scrolling, both schemes, copy, insertion and Malayalam input passed in jsdom.');
}
async function testUnicode() {
  const app=start(source,'https://example.github.io/indic-brahmi/');
  const {doc,el,w,event,click,set,tick,select,runs}=app;
  const field=el('latin'), raw=el('raw');
  function type(node,value) {
    node.focus();
    node.value=value;
    event(node,'input',{inputType:'insertFromPaste'});
  }
  async function checkCopy(expected) {
    click('copyNative');await tick();
    assert.deepEqual(app.clipboard,{'text/plain':expected});
  }
  assert.deepEqual(Array.from(doc.querySelectorAll('#tester textarea'),n=>n.id),['raw','latin']);
  assert.equal(field.labels[0].textContent,'Input');
  assert.deepEqual(Array.from(doc.querySelectorAll('.schemes button'),b=>b.textContent),['ISO 15919','ITRANS','Unicode']);
  assert(el('previewHead').contains(el('copyNative')) && el('previewHead').contains(el('copy')));
  const spaced='𑀪𑀭𑁰 𑀕𑁄';
  set('family',ma);
  type(field,'bhar:: gō');
  assert.equal(raw.value,spaced);
  await checkCopy('ഭർ ഗോ');
  click('useITRANS');
  assert.equal(field.value,'bhar:: gO');
  await checkCopy('ഭർ ഗോ');
  click('toggleKeys');
  click('useUnicode');
  assert(el('letterPanel').hidden && el('relatedRow').hidden && el('itransTips').hidden);
  assert(el('endingsControl').hidden && el('toggleKeys').hidden);
  assert.equal(el('useUnicode').getAttribute('aria-pressed'),'true');
  assert.equal(field.value,'ഭർ ഗോ');
  assert.equal(raw.value,spaced);
  type(field,'ഭർ ഗോ');
  assert.equal(doc.activeElement,field);
  await checkCopy('ഭർ ഗോ');
  click('copy');await tick();
  assert.equal(app.clipboard['text/plain'],spaced);
  assert(app.clipboard['text/html'].includes(ma));
  field.focus();field.select();
  assert(!event(field,'copy',{clipboardData:{setData(){}}}).defaultPrevented);
  type(raw,spaced+'\n\n'+ki);
  assert.equal(field.value,'ഭർ ഗോ\n\nകി');
  await checkCopy('ഭർ ഗോ\n\nകി');
  type(field,'കോ');
  assert.equal(field.value,'കോ');
  assert.equal(raw.value,'𑀓𑁄');
  await checkCopy('കോ');
  type(field,'ന്\u200d');
  assert.equal(raw.value,'𑀦𑁰');
  await checkCopy('ൻ');
  event(field,'compositionstart');
  field.value='മഴ';
  event(field,'input',{isComposing:true});
  assert.equal(raw.value,'𑀦𑁰');
  event(field,'compositionend');
  assert.equal(raw.value,'𑀫𑀵');
  type(field,'ക് ൿ ര് ർ');
  assert.equal(raw.value,'𑀓𑁆 𑀓𑁰 𑀭𑁆 𑀭𑁰');
  type(field,'ൎ abc 😀');
  assert.equal(raw.value,'ൎ abc 😀');
  assert.match(el('latinNote').textContent,/U\+0D4E/);
  type(field,'കി कि கி\nಕಿ ❤️');
  assert.equal(raw.value,ki+' '+ki+' '+ki+'\n'+ki+' ❤️');
  set('family',na);
  await checkCopy('कि कि कि\nकि ❤️');
  assert.equal(field.value,'കി कि கி\nಕಿ ❤️');
  type(field,'കി');
  click('useISO');
  assert.equal(field.value,'ki');
  assert(!el('toggleKeys').hidden && !el('endingsControl').hidden);
  type(field,'ki');
  click('useUnicode');
  assert.equal(field.value,'കി');
  const table=read('mapping.tsv').trimEnd().split(/\r?\n/).map(row=>row.split('\t'));
  const ka=table.find(r=>r[0]==='U+11013'), signI=table.find(r=>r[0]==='U+1103A');
  let count=0;
  for (const name of fonts) {
    const col=table[0].indexOf(name);
    assert(col>=2);
    if (name==='Kodava-Brahmi') continue;
    // Read each script with the default Brahmi font, then change only the output.
    const word=ka[col]+signI[col];
    set('family','Brahmi');
    click('clearLatin');
    type(field,word);
    assert.equal(raw.value,ki,name);
    await checkCopy(ki);
    set('family',name);
    await checkCopy(word);
    assert.equal(field.value,word);
    set('family',na);
    await checkCopy('कि');
    assert.equal(field.value,word);
    ++count;
  }
  assert.equal(count,33);
  set('family',ma);
  type(field,'കി');
  doc.querySelector('.nativeCopy[data-font="Nagari-Brahmi"]').click();await tick();
  assert.deepEqual(app.clipboard,{'text/plain':'कि'});
  assert.equal(el('family').value,ma);
  assert.equal(field.value,'കി');
  set('family',ta);
  type(raw,'𑀖𑀕');
  assert.equal(field.value,'கக');
  assert.match(el('latinNote').textContent,/several Brahmi/);
  field.focus();field.setSelectionRange(0,1);
  event(field,'beforeinput',{inputType:'deleteContentBackward'});
  type(field,'க');
  assert.equal(raw.value,'𑀕');
  type(field,'க!');
  assert.equal(raw.value,'𑀕!');
  field.select();
  event(field,'beforeinput',{inputType:'insertFromPaste'});
  type(field,'க');
  assert.equal(raw.value,'𑀓');
  set('family','Kodava-Brahmi');
  assert(!field.disabled && el('copyNative').disabled);
  assert.equal(field.value,'க');
  assert.equal(raw.value,'𑀓');
  set('family',ma);
  await checkCopy('ക');
  assert.equal(field.value,'க');
  click('example');
  const original=runs();
  click('copyDocUnicode');await tick();
  assert.deepEqual(app.clipboard,{'text/plain':'മലയാളം हिन्दी தமிழ் తెలుగు'});
  select(0,original[0][1].length-1);
  click('copyDocUnicode');await tick();
  assert.deepEqual(app.clipboard,{'text/plain':'മലയാളം'});
  assert.deepEqual(runs(),original);
  // Simulate a browser which allows copying only through a copy event.
  w.navigator.clipboard.write=async ()=>{throw Error('write blocked');};
  let fallback={};
  doc.execCommand=action=>{
    assert.equal(action,'copy');
    return event(doc,'copy',{clipboardData:{setData:(key,value)=>{fallback[key]=value;}}}).defaultPrevented;
  };
  click('copyNative');await tick();
  assert.deepEqual(fallback,{'text/plain':'ക'});
  click('clearLatin');
  assert.equal(field.value,'');
  assert(el('copyNative').disabled);
  w.close();
  assert.deepEqual(errors,[]);
  console.log('Unicode interface passed. One input with three modes, preview copying in Brahmi and 32 other profiles, mixed Unicode input, IME, script changes, ambiguous Tamil, comparison cards and document selections passed in jsdom.');
}
async function testLatinField() {
  const app=start();
  const {w,doc,el,set,click,event,paper,runs}=app;
  const latin=el('latin'), raw=el('raw'), mode=el('mlEndings');
  const type=value=>{latin.focus();latin.value=value;event(latin,'input');};
  const grid=[...doc.querySelectorAll('.print')];
  assert.equal(latin.value,'ki');
  assert.equal(raw.value,ki);
  for(const sample of doc.querySelectorAll('#presets button')){
    sample.click();
    const expected=raw.value;
    assert.equal(latin.value,sample.textContent);
    type(sample.textContent);
    assert.equal(raw.value,expected);
    assert(grid.every(cell=>cell.textContent===expected));
    click('useITRANS');
    assert.equal(latin.value,sample.textContent);
    assert(latin.value && /^[\x00-\x7f]+$/.test(latin.value));
    type(sample.textContent);
    assert.equal(raw.value,expected);
    click('useISO');
    assert.equal(raw.value,expected);
  }
  type('Maḻa');
  click('useITRANS');
  assert.equal(latin.value,'mazha');
  assert.equal(raw.value,'𑀫𑀵');
  assert(!el('itransTips').hidden);
  click('useISO');assert.equal(latin.value,'Maḻa');
  click('useITRANS');type('shrii');
  click('useISO');assert.equal(latin.value,'śrī');
  click('useITRANS');assert.equal(latin.value,'shrii');
  set('family',ma);
  assert.equal(raw.value,'𑀰𑁆𑀭𑀻');
  click('copy');await app.tick();
  assert.equal(app.clipboard['text/plain'],'𑀰𑁆𑀭𑀻');
  click('copyNative');await app.tick();
  assert.equal(app.clipboard['text/plain'],'ശ്രീ');
  click('useUnicode');type('ശ്രീ');
  assert.equal(raw.value,'𑀰𑁆𑀭𑀻');
  click('useITRANS');type('shrI');
  assert.equal(raw.value,'𑀰𑁆𑀭𑀻');
  set('family',na);
  assert.equal(raw.value,'𑀰𑁆𑀭𑀻');
  click('copyNative');await app.tick();
  assert.equal(app.clipboard['text/plain'],'श्री');
  type('namaste');
  assert(raw.value.endsWith('𑁳'));
  el('longEO').click();
  assert(raw.value.endsWith('𑁂'));
  const longText=raw.value;
  set('family',na);
  assert.equal(raw.value,longText);
  click('useISO');assert.equal(latin.value,'namastē');
  type('telugu');click('useITRANS');
  assert.equal(latin.value,'telugu');
  assert.equal(el('longEO').checked,false);
  type('malayALaM');
  set('family',ma);
  assert.equal(raw.value,'𑀫𑀮𑀬𑀸𑀴𑀁');
  click('copy');await app.tick();
  assert.equal(app.clipboard['text/plain'],raw.value);
  assert(app.clipboard['text/html'].includes(ma));
  click('useISO');
  assert.equal(latin.value,'malayāḷaṁ');
  assert(el('itransTips').hidden);
  assert.equal(el('family').value,ma);
  for (const [line,expected] of [['k','𑀓𑁆'],['kh','𑀔𑁆'],['kha','𑀔'],['ki',ki],['','']]) {
    type(line);
    assert.equal(raw.value,expected);
    assert.equal(el('copy').disabled,!line);
    assert.equal(el('insert').disabled,!line);
  }
  type('Ki');
  for(const font of fonts) {
    set('family',font);
    assert.equal(raw.value,ki);
    assert.equal(raw.style.fontFamily,'"'+font+'", serif');
    assert.equal(latin.value,'Ki');
    assert.equal(el('codes').textContent,'U+11013 · U+1103A');
  }
  set('family',ma);
  type('maLa');
  latin.setSelectionRange(2,3);
  click('toggleKeys');
  assert.equal(el('letterPanel').hidden,false);
  const letters=[...doc.querySelectorAll('#latinKeys button')];
  assert.deepEqual(letters.map(k=>k.textContent),specialKeys);
  letters.find(k=>k.textContent==='ḻ').click();
  assert.equal(latin.value,'maḻa');
  assert.equal(latin.selectionStart,3);
  assert.equal(doc.activeElement,latin);
  assert.equal(raw.value,'𑀫𑀵');
  latin.select();
  assert.equal(event(latin,'copy',{clipboardData:{setData(){}}}).defaultPrevented,false);
  click('copy');await app.tick();
  assert.equal(app.clipboard['text/plain'],raw.value);
  assert(app.clipboard['text/html'].includes(ma));
  click('insert');
  assert.deepEqual(runs(),[[ma,'𑀫𑀵']]);
  type('malayāḷam, avan');
  assert(!mode.checked);
  assert(raw.value.endsWith('𑀦𑁆'));
  mode.click();
  assert(mode.checked);
  assert.equal(raw.value,'𑀫𑀮𑀬𑀸𑀴𑀁, 𑀅𑀯𑀦𑁰');
  const old=raw.value;
  set('family',na);assert.equal(raw.value,old);
  assert.equal(latin.value,'malayāḷam, avan');
  mode.click();
  type('Śrī'.normalize('NFD')+'\nki');
  assert.equal(raw.value,'𑀰𑁆𑀭𑀻\n'+ki);
  assert.equal(latin.rows,4);
  const before=raw.value;
  latin.value='ā';
  event(latin,'input',{isComposing:true});
  assert.equal(raw.value,before);
  event(latin,'compositionend');
  assert.equal(raw.value,'𑀆');
  type('X q ₹ 123');
  assert.equal(raw.value,'X q ₹ 123');
  assert(!el('latinNote').hidden);
  raw.value=lipi;event(raw,'input');
  assert.equal(latin.value,'lipi');
  assert(el('latinNote').hidden);
  raw.value='𑁵';event(raw,'input');
  assert.equal(latin.value,'');
  assert(!el('latinNote').hidden);
  mode.click();assert.equal(raw.value,'𑁵');
  set('family',ma);
  click('useUnicode');
  type('മഴ');
  click('useISO');
  assert.equal(latin.value,'maḻa');
  click('clearLatin');
  assert.equal(raw.value,'');
  assert.equal(latin.value,'');
  assert.equal(paper.textContent,'𑀫𑀵');
  w.close();
  assert.deepEqual(errors,[]);
  console.log('Latin field passed. All 11 presets and 34 font changes, partial input, IME composition, special-letter insertion, plain and rich copying, reverse updates and editor insertion passed.');
}
function testRelatedLetters() {
  const {doc,el,w,event,click,set}=start();
  const field=el('latin'), preview=el('raw'), row=el('relatedRow');
  function type(text) {
    field.focus();
    field.value=text;
    field.setSelectionRange(text.length,text.length);
    event(field,'input');
  }
  function highlight(start,end=start) {
    field.focus();
    field.setSelectionRange(start,end);
    event(field,start===end?'selectionchange':'select');
  }
  const options=(group='related')=>[...el(group).querySelectorAll('button')];
  const codes=group=>options(group).map(b=>b.dataset.code);
  const glyphs=group=>options(group).map(b=>b.firstElementChild.textContent);
  function choose(code,focus=false) {
    const btn=options('relatedRow').find(b=>b.dataset.code===code);
    assert(btn,code+' missing among '+codes('relatedRow'));
    if (focus) btn.focus();
    else assert(event(btn,'mousedown').defaultPrevented);
    btn.click();
    assert.equal(doc.activeElement,field);
    assert.equal(field.selectionStart,field.selectionEnd);
    assert([...doc.querySelectorAll('.print')].every(cell=>cell.textContent===preview.value));
  }
  assert(row.hidden);
  type('s');
  assert(!row.hidden);
  assert.deepEqual(codes(),['sa','śa','ṣa']);
  assert.deepEqual(glyphs(),['𑀲','𑀰','𑀱']);
  assert.deepEqual(codes('halfLetters'),['s','ś','ṣ']);
  assert.deepEqual(glyphs('halfLetters'),['𑀲𑁆','𑀰𑁆','𑀱𑁆']);
  assert.equal(el('sampleLabel').textContent,'Samples');
  for (const name of fonts) {
    set('family',name);
    for (const b of options('relatedRow')) assert.equal(b.firstElementChild.style.fontFamily,preview.style.fontFamily);
    assert.equal(preview.value,'𑀲𑁆');
  }
  set('family',ma);
  choose('ś',true);
  assert.equal(field.value,'ś');
  assert.equal(preview.value,'𑀰𑁆');
  assert.equal(field.selectionStart,1);
  type('ki\nsita\nki');
  highlight(3,4);
  choose('ṣi');
  assert.equal(field.value,'ki\nṣita\nki');
  assert.equal(field.selectionEnd,4);
  assert.equal(preview.value,ki+'\n𑀱𑀺𑀢\n'+ki);
  highlight(3,6);
  assert(row.hidden);
  type('s\u0301a');
  highlight(2);
  choose('ṣa');
  assert.equal(field.value,'ṣa');
  type('maḷa');
  highlight(2,3);
  choose('ḻa');
  assert.equal(preview.value,'𑀫𑀵');
  type('th');
  choose('ṭh');
  assert.equal(field.value,'ṭh');
  type('k');
  choose('kh');
  assert.equal(preview.value,'𑀔𑁆');
  type('ki');
  choose('kī');
  assert.equal(preview.value,'𑀓𑀻');
  choose('k');
  assert.equal(field.value,'k');
  assert.equal(preview.value,'𑀓𑁆');
  choose('ka');
  assert.equal(preview.value,'𑀓');
  type('r');
  set('family',na);
  assert(el('chilluLetters').hidden);
  set('family',ma);
  assert.deepEqual(codes('chilluLetters'),['r::']);
  assert.deepEqual(glyphs('chilluLetters'),['𑀭𑁰']);
  choose('r::');
  assert.equal(preview.value,'𑀭𑁰');
  choose('r');
  assert.equal(preview.value,'𑀭𑁆');
  for (const [scheme,go] of [['useISO','gō'],['useITRANS','gO']]) {
    click(scheme);
    const iso=scheme==='useISO';
    const keys=(iso ? 'k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś ṣ s h ḷ ḻ ṟ ṉ'
      : 'k kh g gh ~N ch Ch j jh ~n T Th D Dh N t th d dh n p ph b bh m y r l v sh Sh s h L zh R nx').split(' ');
    assert.equal(keys.length,37);
    const supported=Array.from('𑀡𑀦𑀭𑀮𑀴𑀓𑀫𑀬𑀵');
    let seen=0;
    for (const [index,code] of keys.entries()) {
      const letter=String.fromCodePoint(0x11013+index);
      type(code+'a');
      assert.equal(preview.value,letter,code);
      const bare=code+(iso?'':'.h');
      assert(codes('halfLetters').includes(bare),code);
      choose(bare);
      assert.equal(field.value,bare);
      assert.equal(preview.value,letter+'𑁆');
      if (supported.includes(letter)) {
        choose(code+'::');
        assert.equal(preview.value,letter+'𑁰');
        ++seen;
      }
    }
    assert.equal(seen,9);
    type('bhar');
    choose('r::',true);
    assert.equal(field.value,'bhar::');
    assert(!el('mlEndings').checked);
    type(field.value+' go');
    assert(glyphs().includes('𑀕𑁄'));
    choose(go);
    assert.equal(preview.value,'𑀪𑀭𑁰 𑀕𑁄');
    assert.equal(field.value,'bhar:: '+go);
    type('ki\nbhar'+go+'\nki');
    highlight(6,7);
    choose('r::');
    assert.equal(preview.value,ki+'\n𑀪𑀭𑁰𑀕𑁄\n'+ki);
    assert.equal(field.selectionEnd,9);
    type('bhar '+go);
    el('mlEndings').click();
    assert.equal(preview.value,'𑀪𑀭𑁰 𑀕𑁄');
    highlight(4);
    choose('r.h');
    assert.equal(preview.value,'𑀪𑀭𑁆 𑀕𑁄');
    choose('r::');
    assert.equal(preview.value,'𑀪𑀭𑁰 𑀕𑁄');
    type('bhar:'+go);
    assert.equal(preview.value,'𑀪𑀭𑁰𑀕𑁄');
    el('mlEndings').click();
  }
  click('useITRANS');
  type('s');
  assert.deepEqual(codes(),['s','sh','Sh','shh','S']);
  assert.deepEqual(glyphs(),['𑀲','𑀰','𑀱','𑀱','𑀱']);
  assert.deepEqual(codes('halfLetters'),['s.h','sh.h','Sh.h','shh.h','S.h']);
  assert.deepEqual(glyphs('halfLetters'),['𑀲𑁆','𑀰𑁆','𑀱𑁆','𑀱𑁆','𑀱𑁆']);
  choose('sh.h');
  assert.equal(field.value,'sh.h');
  assert.equal(preview.value,'𑀰𑁆');
  choose('Sh.h');
  assert.equal(field.value,'Sh.h');
  assert.equal(preview.value,'𑀱𑁆');
  choose('sh');
  assert.equal(field.value,'sh');
  assert.equal(preview.value,'𑀰');
  choose('Sh');
  assert.equal(field.value,'Sh');
  assert.equal(preview.value,'𑀱');
  choose('shh');
  assert.equal(field.value,'shh');
  choose('s');
  assert.equal(field.value,'s');
  type('ki\nshiva\nki');
  highlight(4);
  choose('Shi');
  assert.equal(field.value,'ki\nShiva\nki');
  assert.equal(field.selectionEnd,5);
  assert.equal(preview.value,ki+'\n𑀱𑀺𑀯\n'+ki);
  highlight(3,5);
  choose('si');
  assert.equal(field.value,'ki\nsiva\nki');
  type('n');
  for (const code of ['N','nx','~N','~n','JN']) assert(codes().includes(code));
  choose('~n');
  assert.equal(field.value,'~n');
  type('z');
  choose('zh');
  assert.equal(preview.value,'𑀵');
  type('R^');
  choose('R^i');
  assert.equal(field.value,'R^i');
  type('e');
  el('longEO').click();
  assert(glyphs().every(g=>g==='𑀏'));
  type('s');
  event(field,'compositionstart');
  assert(row.hidden);
  field.value='sh';
  event(field,'input',{isComposing:true});
  assert(row.hidden);
  event(field,'compositionend');
  choose('Sh');
  assert.equal(field.value,'Sh');
  type('Sh ');
  assert(row.hidden);
  click('clearLatin');
  assert(row.hidden);
  assert.equal(el('sampleLabel').textContent,'Try');
  assert.equal(doc.querySelectorAll('#presets button').length,11);
  w.close();
  assert.deepEqual(errors,[]);
  console.log('Related letters passed. Tested full and half forms in all 34 families, Malayalam chillus, vowel signs, ISO and ITRANS aliases, selection, multiline text, composition and focus.');
}
function testPickers() {
  const {doc,el,w,sel,search,select,event,paper,runs,click,input}=start();
  const sample=el('familySearch'), editor=el('docFontSearch');
  const key=(node,key,flags={})=>event(node,'keydown',{key,...flags});
  const current=node=>el(node.getAttribute('aria-activedescendant'));
  assert.equal(doc.querySelectorAll('[role=combobox]').length,2);
  for(const id of ['family','docFont']){
    const field=el(id+'Search');
    assert(el(id).hidden);
    assert(field.labels.length && field.labels[0].textContent.includes('ont'));
    assert.equal(field.value,'Brahmi');
    assert.equal(field.getAttribute('aria-expanded'),'false');
    assert.deepEqual(search(id,''),fonts);
    for(const font of fonts){
      assert.equal(search(id,font.toUpperCase())[0],font);
      assert.equal(current(field).querySelector('.fontGlyph').textContent,ki);
      assert.equal(current(field).getAttribute('aria-selected'),'true');
      assert.equal(current(field).getAttribute('aria-label'),font);
      assert.equal(el(id).value,'Brahmi');
    }
    key(field,'Escape');
    assert.equal(field.value,'Brahmi');
    assert.equal(field.getAttribute('aria-expanded'),'false');
    assert(!field.hasAttribute('aria-activedescendant'));
  }
  const toggle=sample.parentElement.querySelector('button');
  toggle.click();
  assert.equal(sample.getAttribute('aria-expanded'),'true');
  toggle.click();
  assert.equal(sample.getAttribute('aria-expanded'),'false');
  assert.deepEqual(search('family','  TULU  '),['Tigalari-Brahmi']);
  assert.deepEqual(search('family','GRANTHA'),['Grandhi-Brahmi']);
  assert.deepEqual(search('family','Ol Chiki'),['Ol-Chiki-Brahmi']);
  assert.deepEqual(search('family','sanTali'),['Ol-Chiki-Brahmi']);
  assert.equal(search('family','Ho')[0],'Warang-Citi-Brahmi');
  assert.deepEqual(search('family','mlym'),[ma]);
  key(sample,'Enter',{isComposing:true});
  assert.equal(el('family').value,'Brahmi');
  key(sample,'Enter');
  assert.equal(el('family').value,ma);
  assert.equal(el('raw').style.fontFamily,'"'+ma+'", serif');
  assert.equal(sample.value,ma);
  key(sample,'ArrowDown');
  assert.equal(current(sample).getAttribute('aria-label'),ma);
  key(sample,'Escape');
  assert.deepEqual(search('family','deva'),[na]);
  key(sample,'Tab');
  assert.equal(sample.value,ma);
  search('family','kannada');
  el('raw').focus();
  assert.equal(sample.value,ma);
  click('insert');
  assert.deepEqual(runs(),[[ma,ki]]);
  input(' ');
  input(lipi);
  const original=paper.textContent;
  select(0,ki.length);
  assert.equal(editor.value,ma);
  assert.deepEqual(search('docFont','does not exist'),[]);
  assert.equal(doc.querySelector('#docFontChoices + .noFonts').hidden,false);
  assert(!editor.hasAttribute('aria-activedescendant'));
  key(editor,'Enter');
  assert.equal(el('docFont').value,ma);
  key(editor,'Escape');
  assert.equal(doc.activeElement,paper);
  assert.equal(sel.toString(),ki);
  assert.equal(paper.textContent,original);
  const both=['Masaram-Gondi-Brahmi','Gunjala-Gondi-Brahmi'];
  assert.deepEqual(search('docFont','gondi'),both);
  const searchCopy=[];
  assert.equal(event(editor,'copy',{clipboardData:{setData:(...args)=>searchCopy.push(args)}}).defaultPrevented,false);
  assert.deepEqual(searchCopy,[]);
  key(editor,'ArrowUp');
  assert.equal(current(editor).getAttribute('aria-label'),both[1]);
  key(editor,'ArrowDown');
  assert.equal(current(editor).getAttribute('aria-label'),both[0]);
  key(editor,'ArrowDown');
  key(editor,'Enter');
  assert.deepEqual(runs(),[[both[1],ki],[ma,' '+lipi]]);
  assert.equal(editor.value,both[1]);
  assert.equal(sample.value,ma);
  assert.equal(sel.toString(),ki);
  select(0,original.length);
  assert.equal(editor.value,'Mixed fonts');
  search('docFont','Hindi');
  const target=current(editor).querySelector('.fontName');
  assert(event(target,'mousedown').defaultPrevented);
  target.click();
  assert.deepEqual(runs(),[[na,original]]);
  click('undo');assert.equal(editor.value,'Mixed fonts');
  click('redo');assert.equal(editor.value,na);
  select(original.length);
  search('docFont','tamil');
  key(editor,'Enter');
  input(ki);
  assert.deepEqual(runs(),[[na,original],[ta,ki]]);
  w.close();
  assert.deepEqual(errors,[]);
  console.log('Font search passed. Both comboboxes matched all 34 families. Aliases, codes, keyboard and mouse selection, empty results, cancellation, mixed fonts and typing passed.');
}
(async()=>{
  testAbout();
  await testSymbolShortcuts();
  await testBookmarks();
  await testMultiline();
  await testUnicode();
  await testLatinField();
  testRelatedLetters();
  testPickers();
  const app=start();
  const {paper,select,copy,paste,input,set,click,runs,word,el,event,key}=app;
  assert.equal(paper.textContent,'');
  assert(el('saveDoc').disabled);
  const expected=[];
  for (const font of fonts) {
    const item=word(font);
    assert.equal(item['text/plain'],ki);
    assert(item['text/html'].includes(font));
    const a=paper.textContent.length;
    select(a);
    paste(item);
    expected.push([font,ki]);
    assert.deepEqual(runs(),expected);
    select(a,a+ki.length);
    assert.deepEqual(copy(),item);
  }
  select(0,paper.textContent.length);
  assert.equal(el('docFont').value,'');
  const all=copy();
  assert.equal(all['text/plain'],ki.repeat(fonts.length));
  assert.equal((all['text/html'].match(/<span /g)||[]).length,fonts.length);
  assert.equal(el('copyDoc').textContent,'Copy Rich Text');
  click('copyDoc');
  await app.tick();
  assert.deepEqual(app.clipboard,all);
  const target=start();
  target.select(0);
  target.paste(all);
  assert.deepEqual(target.runs(),expected);
  target.w.close();
  select(0,paper.textContent.length);
  input('','deleteContentBackward');
  assert.equal(paper.textContent,'');
  click('example');
  const example=runs();
  assert.deepEqual(example.map(r=>r[0]),[ma,na,ta,'Telugu-Brahmi']);
  const [first,second]=example.map(r=>r[1]);
  const at=first.length,stop=at+second.trimEnd().length;
  select(at,stop);
  assert.equal(el('docFont').value,na);
  const before=paper.textContent;
  set('docFont','Bengali-Brahmi');
  assert.equal(paper.textContent,before);
  assert.deepEqual(runs(),[example[0],['Bengali-Brahmi',second.trimEnd()],[na,' '],...example.slice(2)]);
  assert.equal(app.sel.toString(),second.trimEnd());
  click('undo');assert.deepEqual(runs(),example);
  click('redo');assert.equal(el('docFont').value,'Bengali-Brahmi');
  key('z');assert.deepEqual(runs(),example);
  key('z',{shiftKey:true});assert.equal(el('docFont').value,'Bengali-Brahmi');
  key('z');
  select(0,stop);
  const cut=copy(paper,'cut');
  assert.equal(cut['text/plain'],before.slice(0,stop));
  assert.equal(paper.textContent,before.slice(stop));
  paste(cut);assert.deepEqual(runs(),example);
  select(0,paper.textContent.length);
  set('docFont','Brahmi');assert.deepEqual(runs(),[['Brahmi',before]]);
  input('','deleteContentBackward');
  set('docFont',ma);
  input(ki);input(' ');
  set('docFont',ta);
  input(lipi);
  assert.deepEqual(runs(),[[ma,ki+' '],[ta,lipi]]);
  input(null,'insertParagraph');
  paste({'text/plain':'English & മലയാളം / हिन्दी'});
  const same=paper.textContent;
  assert.equal(same,ki+' '+lipi+'\nEnglish & മലയാളം / हिन्दी');
  select(0,same.length);
  const multi=copy();
  assert.equal(multi['text/plain'],same);
  assert(multi['text/html'].includes('&amp;'));
  assert(multi['text/html'].includes('<br>'));
  paste(multi);
  assert.equal(paper.textContent,same);
  select(0,same.length);
  input('','deleteContentBackward');
  set('family',ma);
  click('insert');
  app.doc.querySelector('button.place[data-font="Tamil-Brahmi"]').click();
  assert.equal(paper.textContent,ki+' '+ki);
  assert.deepEqual(runs(),[[ma,ki],[ta,' '+ki]]);
  select(0,ki.length);set('docFont',na);
  assert.equal(copy()['text/plain'],ki);
  assert(copy()['text/html'].includes('Nagari-Brahmi'));
  const oldText=paper.textContent;
  set('family','Gunjala-Gondi-Brahmi');
  app.doc.querySelectorAll('#presets button')[3].click();
  assert.equal(paper.textContent,oldText);
  select(0,oldText.length);
  const pasted='<div><font face="Tamil-Brahmi">'+ki+'</font></div><p style="font-family: Malayalam-Brahmi, serif">'+lipi+'</p>';
  paste({'text/html':pasted});
  assert.deepEqual(runs(),[[ta,ki],[ma,'\n'+lipi]]);
  select(0,paper.textContent.length);
  paste({'text/html':'<span style="font-family: Tamil-Brahmi" onclick="unsafe()">'+ki+'<img src="bad"><script>bad()</script></span>'});
  assert.deepEqual(runs(),[[ta,ki]]);
  assert(!paper.querySelector('img,script,[onclick]'));
  assert(!app.w.bad);
  input('','deleteContentBackward');
  assert.equal(paper.textContent,'');
  input('🌿');
  input('','deleteContentBackward');
  assert.equal(paper.textContent,'');
  set('docFont',na);
  event(paper,'compositionstart');
  paper.textContent='हिन्दी';
  event(paper,'input',{isComposing:true});
  event(paper,'compositionend');
  assert.deepEqual(runs(),[[na,'हिन्दी']]);
  input(' ');
  paste(all);
  const literal='\n</script><img src=x onerror=bad()> & "test"';
  input(literal);
  const savedRuns=runs();
  click('saveDoc');
  const saved=await app.saved.text();
  assert(!saved.includes('<img src=x onerror=bad()>'));
  const reopened=start(saved,'about:blank');
  assert.equal(reopened.doc.querySelector('header nav a[href$="about.html"]').href,'https://indic-brahmi.github.io/about.html');
  assert.equal(reopened.doc.querySelector('header nav a:last-child').href,'https://rahul.gopinath.org/');
  assert.equal(reopened.el('allFonts').href,'https://indic-brahmi.github.io/Indic-Brahmi-Fonts.zip');
  assert.equal(reopened.doc.querySelector('#grid h3 a').href,'https://indic-brahmi.github.io/fonts/Brahmi.ttf');
  assert.deepEqual(Array.from(reopened.doc.querySelectorAll('#latinKeys button'),k=>k.textContent),specialKeys);
  reopened.el('latin').value='ka';
  reopened.event(reopened.el('latin'),'input');
  assert.equal(reopened.el('raw').value,'𑀓');
  reopened.click('useITRANS');
  reopened.el('latin').value='mazha';
  reopened.event(reopened.el('latin'),'input');
  assert.equal(reopened.el('raw').value,'𑀫𑀵');
  reopened.set('family',ma);
  reopened.click('useUnicode');
  assert.equal(reopened.el('latin').value,'മഴ');
  assert.deepEqual(reopened.runs(),savedRuns);
  assert.equal(reopened.paper.textContent,paper.textContent);
  assert.equal(reopened.el('docFont').options.length,35);
  assert.equal(reopened.doc.querySelectorAll('.print').length,34);
  assert.equal((saved.match(/@font-face/g)||[]).length,34);
  assert(!reopened.paper.querySelector('img,script'));
  assert.equal(reopened.doc.querySelectorAll('[role=combobox]').length,2);
  reopened.select(0,5);
  assert.deepEqual(reopened.search('docFont','tamil'),[ta]);
  reopened.event(reopened.el('docFontSearch'),'keydown',{key:'Enter'});
  assert.equal(reopened.runs()[0][0],ta);
  reopened.click('undo');
  assert.deepEqual(reopened.runs(),savedRuns);
  reopened.w.close();app.w.close();
  assert.deepEqual(errors,[]);
  console.log('Editor passed. DOM tests covered copying and pasting all 34 fonts, partial ranges, mixed-font round trips, insert, switching, typing, composition, line breaks, deletion, cut, undo, redo, sanitization, save and reopening. OS clipboard and download were simulated.');
})().catch(e=>{console.error(String(e.stack).slice(0,1600));process.exitCode=1;});

