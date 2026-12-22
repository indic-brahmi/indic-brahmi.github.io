// Run offline with Node.js. Validate payloads and exercise the page's events
// using a minimal set of element stubs. This is not a browser layout test.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const path = require('node:path');
const vm = require('node:vm');
const read = file => fs.readFileSync(path.join(__dirname,'..',file));
const frontPage=read('index.html');
assert(frontPage.equals(read('Indic-Brahmi.html')),'Rebuild both pages with source/specimen.py');
assert.equal(read('.nojekyll').length,0);
const html=frontPage.toString('utf8');
assert(!/<(?:iframe|base)\b|http-equiv=["']?refresh/i.test(html));
assert(!/\b(?:src|href)=["']\//i.test(html));
console.log('GitHub Pages entry passed. The root index and the standalone editor are identical and have no redirect or root-relative dependencies.');
const manifest = JSON.parse(read('families.json'));
const families = Object.keys(manifest);
const payloads = [...html.matchAll(/@font-face\{font-family:"([^"]+)";src:url\(data:font\/woff2;base64,([A-Za-z0-9+/=]+)\)/g)];
assert.deepEqual(payloads.map(m => m[1]),families);
for (const [,name,data] of payloads) {
  assert.deepEqual(Buffer.from(data,'base64'),read(manifest[name].web));
}
const choices = [...html.matchAll(/<option value="([^"]+)"/g)].map(m=>m[1]);
assert.deepEqual(choices,families);
const markup = [...html.matchAll(/<div class="print" lang="und-Brah" style="font-family: '([^']+)',serif">([^<]+)<\/div>/g)];
assert.deepEqual(markup.map(m=>m[1]),families);
assert(markup.every(m=>m[2]==='𑀓𑀺'));
// Only the two optional local tab icons can reference separate files.
const iconTag=/<link rel="icon" href="(favicon\.(?:ico|svg))(?:\?v=\d+)?"[^>]*>/g;
for (const file of ['index.html','about.html','India-Languages.html']) {
  const head=read(file).toString('utf8').split('</head>',1)[0];
  assert.deepEqual([...head.matchAll(iconTag)].map(m=>m[1]),['favicon.ico','favicon.svg'],file);
}
assert.equal(read('favicon.ico').readUInt32LE(0),0x00010000);
assert(read('favicon.svg').includes('<svg'));
assert(!/<(?:script|link|img)[^>]*(?:src|href)=/i.test(html.replace(iconTag,'')));
const mk = () => ({
  value:'', textContent:'', style:{}, listeners:{}, dataset:{},
  addEventListener(kind,fn){this.listeners[kind]=fn;},
  setAttribute(k,v){this[k]=v;},toggleAttribute(k,v){this[k]=v;},
  scrollIntoView(){},
  focus(){document.activeElement=this;},
  selectionStart:0,selectionEnd:0,selectionDirection:'none',
  select(){this.setSelectionRange(0,this.value.length);},
  setSelectionRange(a,b,d='none'){this.selectionStart=a;this.selectionEnd=b;this.selectionDirection=d;}
});
const nodes = Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],mk()]));
const displays = families.map(() => ({ ...mk(),parentElement:mk(),contains(n){return n===this || n?.parentElement===this;} }));
const samples = [...html.matchAll(/data-value="([^"]+)"/g)].map(m=>({...mk(),dataset:{value:m[1]}}));
const handlers = {copy:[],keydown:[]};
let selection=null;
const document = {
  getSelection:()=>selection,
  addEventListener(k,f,capture=false){if(capture)handlers[k].unshift(f);else handlers[k].push(f);},
  removeEventListener(k,f){handlers[k]=handlers[k].filter(h=>h!==f);},
  execCommand(action){assert.equal(action,'copy');return nativeCopy();},
  getElementById:id => nodes[id],
  querySelectorAll:q => q==='.print'?displays:samples
};
nodes.raw.value = '𑀓𑀺';
nodes.family.value = families[0];
nodes.family.selectedIndex = 0;
nodes.family.options=choices.map(value=>({value}));
let clipboard;
class ClipboardItem {
  constructor(data){this.data=data;}
}
const navigator = {platform:'MacIntel',clipboard:{write:async items=>{
  assert.equal(items.length,1);
  assert(items[0] instanceof ClipboardItem);
  clipboard={};
  for (const [type,blob] of Object.entries(items[0].data)){
    assert.equal(blob.type,type);
    clipboard[type]=await blob.text();
  }
}}};
function nativeCopy(data) {
  const formats={};
  const event={
    clipboardData:data===undefined ? {setData(type,value){formats[type]=value;}} : data,
    defaultPrevented:false, preventDefault(){this.defaultPrevented=true;}
  };
  for (const cb of handlers.copy) cb(event);
  if(event.defaultPrevented) clipboard=formats;
  return event.defaultPrevented;
}
function expected(text,name) {
  assert.deepEqual(Object.keys(clipboard),['text/html','text/plain']);
  assert.equal(clipboard['text/plain'],text);
  const escaped=text.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('\n','<br>');
  assert.equal(clipboard['text/html'],'<span lang="und-Brah" style="font-family: \''+name+'\'; white-space: pre-wrap">'+escaped+'</span>');
}
function pick(node,text){
  document.activeElement=null;
  selection={rangeCount:1,isCollapsed:false,getRangeAt(){return {commonAncestorContainer:node,toString:()=>text};}};
}
async function key(extra={}){
  const ev={key:'c',ctrlKey:true,preventDefault(){this.defaultPrevented=true;},defaultPrevented:false,...extra};
  for(const cb of handlers.keydown) await cb(ev);
  return ev.defaultPrevented;
}
const program = html.match(/<script>([\s\S]+?)<\/script>/)[1];
const iso=vm.runInNewContext(program+'\nlatinCodec;',{document,navigator,Blob,ClipboardItem},{timeout:2000});
assert.equal(nodes.codes.textContent,'U+11013 · U+1103A');
function testLatin() {
  // Expected code points use Brahmi block order, independently of the encoder.
  const b=n=>String.fromCodePoint(0x11000+n);
  const cs='k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś ṣ s h ḷ ḻ ṟ ṉ'.split(' ');
  const vs='a ā i ī u ū r̥ r̥̄ l̥ l̥̄ ē ai ō au e o'.split(' ');
  const iv=[5,6,7,8,9,10,11,12,13,14,15,16,17,18,0x71,0x72];
  const dv=[0,0x38,0x3a,0x3b,0x3c,0x3d,0x3e,0x3f,0x40,0x41,0x42,0x43,0x44,0x45,0x73,0x74];
  function check(s,expected,ml=false) {
    for(const form of [s,s.normalize('NFD'),s.toUpperCase()]){
      assert.equal(iso.encode(form,ml).text,expected,form);
    }
    const reverse=iso.decode(expected,ml);
    assert.notEqual(reverse,null,s);
    assert.equal(iso.encode(reverse,ml).text,expected,s);
  }
  vs.forEach((v,i)=>check(v,b(iv[i])));
  cs.forEach((c,i)=>{
    const base=b(0x13+i);
    check(c,base+b(0x46));
    vs.forEach((v,j)=>check(c+v,base+(j ? b(dv[j]) : '')));
    cs.forEach((other,j)=>{
      const sep=other==='h' && cs.includes(c+'h')?':':'';
      check(c+sep+other+'a',base+b(0x46)+b(0x13+j));
    });
  });
  check('a:i a:u k:a','𑀅𑀇 𑀅𑀉 𑀓𑁆𑀅');
  check(':aum::om: :swastika:', '࿗࿗ ࿗');
  const plain='𑀰𑁆𑀭𑀻', joined=plain+'\u200d';
  check(':sri:',joined);
  check('śrī :sri:mati',plain+' '+joined+'𑀫𑀢𑀺');
  assert.equal(iso.encode('aum om svastika').text,'𑀒𑀫𑁆 𑁲𑀫𑁆 𑀲𑁆𑀯𑀲𑁆𑀢𑀺𑀓');
  check('ka: ki!\n\t23  —  ā?','𑀓: 𑀓𑀺!\n\t23  —  𑀆?');
  check('am̃ aṁ aḥ ã aĩ aũ','𑀅𑀀 𑀅𑀁 𑀅𑀂 𑀅𑀀 𑀐𑀀 𑀒𑀀');
  check('malayāḷaṃ','𑀫𑀮𑀬𑀸𑀴𑀁');
  check('malayāḷam','𑀫𑀮𑀬𑀸𑀴𑀁',true);
  check('am','𑀅𑀫𑁆');
  check('n:na avan','𑀦𑁰𑀦 𑀅𑀯𑀦𑁰',true);
  check('tamiḻ hindī telugu','𑀢𑀫𑀺𑀵𑁆 𑀳𑀺𑀦𑁆𑀤𑀻 𑀢𑁳𑀮𑀼𑀕𑀼');
  assert.equal(iso.encode('X? Q! 🤝 കി').text,'X? Q! 🤝 കി');
  assert.equal(iso.decode(b(0x75)),null);
  console.log('Latin input passed. Checked 16 independent vowels, 37 bare consonants, 592 syllables and 1,369 consonant pairs, including case, decomposed accents, reverse spelling, separators and Malayalam endings.');
  const it=(s,ml=false,scheme='itrans')=>iso.encode(s,ml,scheme).text;
  assert.equal(it(':om: :aum: :swastika:'),'࿗ ࿗ ࿗');
  assert.equal(it('shrI shrii SRI :sri:'),[plain,plain,plain,joined].join(' '));
  assert.equal(it(':sri:mati'),joined+'𑀫𑀢𑀺');
  assert.equal(iso.decode(joined,false,'itrans'),':sri:');
  assert.equal(iso.decode(joined),':sri:');
  const ivs='a A i I u U R^i R^I L^i L^I E ai O au e o'.split(' ');
  const ics='k kh g gh ~N ch Ch j jh ~n T Th D Dh N t th d dh n p ph b bh m y r l v sh Sh s h L zh R nx'.split(' ');
  assert.equal(ivs.length,vs.length);
  assert.equal(ics.length,cs.length);
  ivs.forEach((v,i)=>assert.equal(it(v),b(iv[i]),v));
  ics.forEach((c,i)=>{
    const base=b(0x13+i);
    assert.equal(it(c),base,c);
    assert.equal(it(c+'.h'),base+b(0x46),c);
    ivs.forEach((v,j)=>{
      const syllable=base+(j ? b(dv[j]) : '');
      assert.equal(it(c+v),syllable,c+v);
      for(let k=0;k<ics.length;k++) {
        const expected=b(0x13+k)+b(0x46)+syllable;
        const latin=iso.decode(expected,false,'itrans');
        assert.notEqual(latin,null,expected);
        assert.equal(it(latin),expected,latin);
      }
    });
  });
  for(const [a,u] of [
    ['mazha','maḻa'],['malayALaM','malayāḷaṁ'],['malayaaLa.m','malayāḷaṁ'],
    ['rAmaH','rāmaḥ'],['shrI shrii SRI','śrī śrī śrī'],['bhArata','bhārata'],
    ['kR^iShNa kRRiShNa kRriShNa','kr̥ṣṇa kr̥ṣṇa kr̥ṣṇa'],['kShEtra xEtra','kṣētra kṣētra'],
    ['j~nAna dnyAna','jñāna jñāna'],['OM AUM','ōṁ ōṁ'],['a.n a.N','aṁ am̃'],
    ['a_i k_ha ga_ii','a:i k:ha gaī'],['tamizh.h','tamiḻ'],['a | a ||','a । a ॥'],
    ['cha ChA chha Tha tha','ca chā cha ṭha tha'],['aa ii uu ee oo','ā ī ū ē ō'],
    ['saMskR^itam.h','saṁskr̥tam'],['RRi RRI LLi LLI','r̥ r̥̄ l̥ l̥̄']
  ]) assert.equal(it(a),iso.encode(u).text,a);
  assert.equal(it('namaste',false,'itransLong'),iso.encode('namastē').text);
  assert.equal(it('avan malayALam',true),iso.encode('avan malayāḷam',true).text);
  console.log('ITRANS passed. Checked case-sensitive letters, aliases, final consonants, separators, markers, optional long e and o, and 21,904 consonant-pair and vowel round trips.');
}
async function test() {
  testLatin();
  assert.equal(samples.length,11);
  assert.equal(families.length,34);
  for (const btn of samples) {
    btn.listeners.click();
    const text = btn.dataset.value;

    const hex = Array.from(text,c=>'U+'+c.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')).join(' · ');
    for (const [i,name] of families.entries()) {
      Object.assign(nodes.family,{value:name,selectedIndex:i});
      nodes.family.listeners.change();
      assert.equal(nodes.raw.value,text);
      if(text==='𑀓 𑀔 𑀕 𑀖' && name==='Tamil-Brahmi') assert.equal(nodes.kept.textContent,'');
      if(text==='𑀓 𑀔 𑀕 𑀖' && name==='Ol-Chiki-Brahmi') assert.equal(nodes.kept.textContent,'Brahmi forms retained for U+11014 · U+11016');
      assert.equal(nodes.codes.textContent,hex);
      assert.equal(nodes.raw.style.fontFamily,'"'+name+'", serif');
      assert(displays.every(e=>e.textContent===text));
      assert.equal(displays.filter(e=>e.parentElement['data-current']).length,1);
      nodes.copy.focus();
      await nodes.copy.listeners.click();
      assert.equal(nodes.copy.textContent,'Copied with font');
      expected(text,name);
      nodes.raw.focus();
      nodes.raw.select();
      assert(nativeCopy());
      expected(text,name);
      // Select a different sample while the editor keeps the chosen font.
      const j=(i+1)%families.length;
      pick({parentElement:displays[j]},text);
      assert(nativeCopy());
      expected(text,families[j]);
      assert.equal(nodes.family.value,name);
    }
  }
  Object.assign(nodes.family,{value:'Malayalam-Brahmi',selectedIndex:1});
  nodes.family.listeners.change();
  nodes.useUnicode.listeners.click();
  for (const [s,raw] of [['കി','𑀓𑀺'],['മഴ','𑀫𑀵'],['മലയാളം','𑀫𑀮𑀬𑀸𑀴𑀁'],['ന്\u200d','𑀦𑁰'],['കോ','𑀓𑁄']]) {
    nodes.latin.value=s;
    nodes.latin.listeners.input();
    assert.equal(nodes.raw.value,raw);
  }
  nodes.latin.value='ൎ';
  nodes.latin.listeners.input();
  assert.match(nodes.latinNote.textContent,/Unmapped/);
  assert.equal(nodes.raw.value,'ൎ');
  const active='Malayalam-Brahmi';
  Object.assign(nodes.family,{value:active,selectedIndex:families.indexOf(active)});
  nodes.family.listeners.change();
  const part='𑀓𑀺';
  const line='𑀯'+part+'  <b>&"\n𑀮𑀺';
  nodes.raw.value=line;
  nodes.raw.listeners.input();
  nodes.raw.focus();
  nodes.raw.setSelectionRange(2,6,'backward');
  assert(nativeCopy());
  expected(part,active);
  assert(await key());
  expected(part,active);
  assert.equal(await key({ctrlKey:false,metaKey:true}),false);
  assert.equal(await key({shiftKey:true}),false);
  navigator.platform='Linux';
  assert.equal(await key(),false);
  navigator.platform='MacIntel';
  await nodes.copy.listeners.click();
  expected(line,active);
  assert(!clipboard['text/html'].includes('<b>'));
  pick(displays[families.indexOf('Tamil-Brahmi')],part);
  assert(nativeCopy());
  expected(part,'Tamil-Brahmi');
  assert(await key());
  expected(part,'Tamil-Brahmi');
  assert(!nativeCopy(null));
  assert(!nativeCopy({setData(){throw Error('blocked');}}));
  pick(nodes.grid,line);
  assert(!nativeCopy());
  pick(nodes.codes,'U+11013');
  assert(!nativeCopy());
  assert(!await key());
  nodes.latin.focus();
  assert(!nativeCopy());
  nodes.raw.focus();
  nodes.raw.setSelectionRange(2,2);
  assert(!nativeCopy());
  assert(!await key());
  // A denied async write must still request HTML in the copy event.
  navigator.clipboard.write=async()=>{throw Error('denied');};
  nodes.raw.setSelectionRange(2,6,'backward');
  nodes.copy.focus();
  await nodes.copy.listeners.click();
  expected(line,active);
  assert.equal(document.activeElement,nodes.copy);
  assert.deepEqual([nodes.raw.selectionStart,nodes.raw.selectionEnd,nodes.raw.selectionDirection],[2,6,'backward']);
  assert.equal(handlers.copy.length,1);
  nodes.raw.focus();
  assert(await key());
  expected(part,active);
  navigator.clipboard=undefined;
  pick(displays[families.indexOf('Nagari-Brahmi')],part);
  assert(await key());
  expected(part,'Nagari-Brahmi');
  document.execCommand=()=>false;
  await nodes.copy.listeners.click();
  assert(!nodes.copyHelp.hidden);
  assert.equal(nodes.copy.textContent,'Copy Brahmi');
  assert.equal(nodes.raw.value,line);
  assert.deepEqual([nodes.raw.selectionStart,nodes.raw.selectionEnd],[0,line.length]);
  assert.equal(handlers.copy.length,1);
  nodes.raw.value='';
  nodes.raw.listeners.input();
  assert.equal(nodes.copy.disabled,true);
  assert(displays.every(e=>e.textContent===''));
  console.log('Demo passed. All 34 embedded fonts match. Node tested 374 font switches with rich and plain copying from the button, editor and samples. Partial selections, Mac shortcuts, HTML escaping, fallback, unrelated content and Malayalam input passed with simulated browser APIs.');
}
test().catch(err=>{console.error(err);process.exitCode=1;});
