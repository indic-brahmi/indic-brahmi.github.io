// These explicit shortcuts are shared by all input modes. Ordinary words and
// ITRANS OM/AUM still spell out the syllable.
const sharedSign='࿗'; // U+0FD7. The font chooses the local form.
const joinedShri='𑀰𑁆𑀭𑀻\u200d'; // Request the continuous form in Malayalam-Brahmi.
const shortcuts=new Map([
  [':aum:',sharedSign],[':om:',sharedSign],[':swastika:',sharedSign],[':sri:',joinedShri]
]);
const symbolPattern=new RegExp([...shortcuts.keys()].join('|'),'gi');
const shortcutText=code=>shortcuts.get(code.toLowerCase());
function expandSymbols(text) {
  return text.replace(symbolPattern,shortcutText);
}
function completeSymbols(field) {
  if (!field.value.includes(':')) return;
  // Work backwards so adjacent codes and pasted text keep their offsets.
  for (const match of [...field.value.matchAll(symbolPattern)].reverse()) {
    const end=match.index+match[0].length;
    const atEnd=field.selectionStart===end && field.selectionEnd===end;
    field.setRangeText(shortcutText(match[0]),match.index,end,atEnd?'end':'preserve');
  }
}

// ISO 15919 and ITRANS input for the shared repertoire. Reuse the project's
// Unicode map. The selected display family is deliberately not an input here.
const latinCodec = (() => {
  function table(keys,chars) {
    const names=keys.split(' '), codes=Array.from(chars,c=>mappings[c]);
    if (names.length!==codes.length || codes.some(c=>!c)) throw Error('Incomplete Brahmi table');
    return new Map(names.map((name,i)=>[name,codes[i]]));
  }
  const consonants=table('k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś ṣ s h ḷ ḻ ṟ ṉ',
                         'കഖഗഘങചഛജഝഞടഠഡഢണതഥദധനപഫബഭമയരലവശഷസഹളഴറഩ');
  const vowels=table('a ā i ī u ū r̥ r̥̄ l̥ l̥̄ e ē ai o ō au','അആഇഈഉഊഋൠഌൡഎഏഐഒഓഔ');
  const signs=table('ā i ī u ū r̥ r̥̄ l̥ l̥̄ e ē ai o ō au','ാിീുൂൃൄൢൣെേൈൊോൗ');
  signs.set('a','');
  const marks=table('m̃ ṁ ḥ','ഁംഃ');
  const virama=mappings['്'], pulli=String.fromCodePoint(0x11070);
  const finals=new Set(['n','ṇ','r','l','ḷ']);
  const digraphs=new Set(['ai','au','kh','gh','ch','jh','ṭh','ḍh','th','dh','ph','bh']);
  const flip=map=>new Map(Array.from(map,([k,v])=>[v,k]));
  const cons=flip(consonants), independent=flip(vowels), dependent=flip(signs), modifiers=flip(marks);
  // Explicit chillus use the Malayalam encoder's complete repertoire.
  // Automatic word endings cover only the five common finals above.
  const chilluKeys=new Set(Object.keys(chillus).map(c=>cons.get(mappings[c])));

  // A Latin base and its combining marks form one unit. Normalize only for
  // matching, so unknown letters, punctuation and spacing pass through intact.
  function isoTokens(text) {
    const result=[];
    for (const match of text.matchAll(/\p{Script=Latin}\p{M}*|./gsu)) {
      const raw=match[0];
      let key=raw.toLowerCase().normalize('NFC'), nasal=false;
      if (key==='ṃ') key='ṁ'; // compatibility with the earlier sample labels
      const nfd=key.normalize('NFD');
      if (nfd.includes('\u0303')) {
        const plain=nfd.replace('\u0303','').normalize('NFC');
        if (vowels.has(plain)) { key=plain; nasal=true; }
      }
      const prev=result[result.length-1];
      if (prev && !prev.nasal && digraphs.has(prev.key+key)) {
        prev.key+=key;
        prev.raw+=raw;
        prev.nasal=nasal;
        continue;
      }
      result.push({raw,key,nasal,start:match.index});
    }
    return result;
  }

  function tokens(text,scheme) {
    const items=scheme==='iso' ? isoTokens(text) : itrans.tokens(text,scheme==='itransLong');
    if (!text.includes('::') && !(scheme==='iso' && text.includes('.h'))) return items;
    // A local override belongs to the preceding consonant. Keep a single
    // colon available for ISO separators, punctuation and medial chillus.
    const result=[];
    for (let i=0;i<items.length;i++) {
      const token=items[i], prev=items[i-1], next=items[i+1];
      const pair=token.raw+(next?.raw || '');
      if (prev && prev.start+prev.raw.length===token.start && next?.start===token.start+1 &&
          ((pair==='::' && chilluKeys.has(prev.key)) ||
           (pair==='.h' && scheme==='iso' && consonants.has(prev.key)))) {
        result.push({start:token.start,raw:pair,key:pair});
        ++i;
      } else result.push(token);
    }
    return result;
  }
  // Show the independent letter in the alphabet. The full encoder determines
  // its vowel sign, virama and contextual shape after insertion in a word.
  function letter(key) {
    return consonants.get(key) || vowels.get(key) || marks.get(key) || (key==='.h' ? virama : '');
  }
  function encode(text,malayalam=false,scheme='iso') {
    const ascii=scheme!=='iso';
    const items=tokens(expandSymbols(text),scheme);
    const unknown=new Set(), out=[];
    for (let i=0;i<items.length;i++) {
      const {raw,key,nasal}=items[i], prev=items[i-1]?.key, next=items[i+1]?.key;
      const after=items[i+2]?.key;
      if (consonants.has(key)) {
        if (next==='::' || next==='.h') {
          out.push(consonants.get(key),next==='::' ? pulli : virama);
          ++i;
          continue;
        }
        const split=next===':' && consonants.has(after) && (!ascii || (malayalam && finals.has(key)));
        const final=!next || (!/[\p{L}\p{M}]/u.test(next) && !split && !(!ascii && next===':' && vowels.has(after)));
        if (malayalam && final && key==='m' && vowels.has(prev)) {
          out.push(marks.get('ṁ'));
          continue;
        }
        out.push(consonants.get(key));
        if (!vowels.has(next)) {
          if (malayalam && finals.has(key) && (final || split)) out.push(pulli);
          else if (!ascii || !(final || marks.has(next))) out.push(virama);
        }
      } else if (vowels.has(key)) {
        out.push((consonants.has(prev) ? signs : vowels).get(key));
        if (nasal) out.push(marks.get('m̃'));
      } else if (marks.has(key)) {
        out.push(marks.get(key));
      } else if (ascii && key==='.h') {
        if (!consonants.has(prev)) out.push(virama);
      } else if (key==='।' || key==='॥') {
        out.push(mappings[key]);
      } else if (key===':' && prev && next && ((!ascii && digraphs.has(prev+next)) ||
          (!ascii && consonants.has(prev) && vowels.has(next)) ||
          (malayalam && finals.has(prev) && consonants.has(next)))) {
        // Break a digraph, separate an independent vowel or mark a medial chillu.
        continue;
      } else {
        if (/[\p{L}\p{M}]/u.test(raw) && !/\p{Script=Brahmi}/u.test(raw)) unknown.add(raw);
        out.push(raw);
      }
    }
    return {text:out.join(''),unknown:[...unknown],items};
  }

  // A preview edit or a preset can populate the input in the other direction.
  // Offer the spelling only when typing it would reproduce every code point.
  function decode(text,malayalam=false,scheme='iso') {
    const ascii=scheme!=='iso';
    const letters=Array.from(text.replaceAll(joinedShri,':sri:')), parts=[];
    for (let i=0;i<letters.length;i++) {
      const c=letters[i], next=letters[i+1];
      let vowel;
      if (cons.has(c)) {
        const name=cons.get(c);
        parts.push(name);
        if (next===virama || next===pulli) {
          const after=letters[i+2];
          if (next===pulli && chilluKeys.has(name) &&
              (!malayalam || !finals.has(name) || independent.has(after))) {
            parts.push('::');
          } else if (next===virama && malayalam && !cons.has(after) &&
                     (finals.has(name) || name==='m')) {
            parts.push('.h');
          } else if (ascii && next===virama) {
            if (!cons.has(after)) parts.push('.h');
          } else if (independent.has(after) || (next===pulli && cons.has(after)) ||
                     (cons.get(after)==='h' && digraphs.has(name+'h'))) parts.push(':');
          ++i;
          continue;
        }
        if (dependent.has(next)) { vowel=dependent.get(next); ++i; }
        else vowel='a';
      } else if (independent.has(c)) vowel=independent.get(c);
      else if (modifiers.has(c)) { parts.push(modifiers.get(c)); continue; }
      else if (c===mappings['।'] || c===mappings['॥']) { parts.push(c===mappings['।']?'।':'॥'); continue; }
      else if (/\p{Script=Brahmi}/u.test(c)) return null;
      else { parts.push(c); continue; }
      parts.push(vowel);
      if (!ascii && vowel==='a' && ['i','u'].includes(independent.get(letters[i+1]))) parts.push(':');
    }
    const spelling=ascii ? itrans.spell(parts) : parts.join('');
    return encode(spelling,malayalam,scheme).text===text ? spelling : null;
  }
  return {encode,decode,tokens,letter,virama,pulli,
    consonant:key=>consonants.has(key),vowel:key=>vowels.has(key),
    chillu:key=>chilluKeys.has(key),autoChillu:key=>finals.has(key)};
})();

const latinInput = (() => {
  const box=byId('latin'), mode=byId('mlEndings'), keys=byId('latinKeys');
  const toggle=byId('toggleKeys'), panel=byId('letterPanel');
  const clear=byId('clearLatin'), clearPreview=byId('clearPreview');
  const longEO=byId('longEO'), iso=byId('useISO'), it=byId('useITRANS');
  const previous=new Map();
  let updateChoices=()=>{};
  const unicode=byId('useUnicode');
  let kind='iso', composing=false;
  const scheme=()=>kind==='itrans' && longEO.checked ? 'itransLong' : kind;
  // Limit the initial height, never the number of lines in the text.
  function fitRows(field) {
    const rows=Math.max(4,field.value.split('\n',8).length);
    if (field.rows!==rows) field.rows=rows;
  }
  function size() {
    fitRows(box);
    fitRows(input);
    clear.disabled=clearPreview.disabled=!box.value && !input.value;
  }
  // Follow the input field in a long passage. The two fonts may wrap at
  // different positions, so use the fraction scrolled instead of pixels.
  function followPreview() {
    const range=input.scrollHeight-input.clientHeight;
    if (!(range>0)) return;
    const source=box.scrollHeight-box.clientHeight;
    const position=source>0 ? box.scrollTop/source : box.selectionEnd/Math.max(1,box.value.length);
    input.scrollTop=range*position;
  }
  box.addEventListener('scroll',followPreview);
  function convert() {
    completeSymbols(box);
    if (kind==='unicode') {
      input.value=unicodeView.read();
      size();
      edit(true);
      followPreview();
      updateChoices();
      return;
    }
    const result=latinCodec.encode(box.value,mode.checked,scheme());
    input.value=result.text;
    size();
    edit(true);
    followPreview();
    let hint='';
    if (result.unknown.length) {
      hint='Kept '+result.unknown.slice(0,8).join(' · ')+' unchanged. These letters have no shared Brahmi mapping.';
      if (kind==='iso' && result.unknown.some(c=>/[ṛṝ]/i.test(c.normalize('NFC')))) hint+=' Use r̥ or r̥̄ for a vocalic r.';
    }
    notice('latinNote',hint);
    updateChoices(result.items);
  }
  function readBrahmi(text) {
    if (kind==='unicode') {
      unicodeView.display(text);
      size();
      updateChoices(null);
      return;
    }
    let hint='';
    if (kind==='itrans' && longEO.checked && /[\u{11071}-\u{11074}]/u.test(text)) {
      longEO.checked=false;
      hint='Short e and o restored for this sample.';
    }
    let value=latinCodec.decode(text,mode.checked,scheme());
    if (value===null) {
      value=latinCodec.decode(text,!mode.checked,scheme());
      if (value!==null) {
        mode.checked=!mode.checked;
        hint='Malayalam endings '+(mode.checked?'enabled':'disabled')+' to match this sample.';
      } else {
        hint='This sample has no exact Latin spelling. Choose Unicode or type in Input to start a new sample.';
      }
    }
    box.value=value ?? '';
    size();
    notice('latinNote',hint);
    updateChoices(null);
  }

  function examples() {
    for (const button of buttons) {
      button.textContent=kind==='unicode' ? scriptCodec.render(family.value,button.dataset.value).text :
        latinCodec.decode(button.dataset.value,false,kind);
    }
  }
  function fontChanged() {
    if (kind==='unicode') {
      examples();
      if (!composing) readBrahmi(input.value);
    }
  }
  function changeScheme(next,focus=true) {
    if (next===kind) return;
    // Keep aliases, capitalization and decomposed marks when switching back.
    if (kind!=='unicode') previous.set(scheme(),box.value);
    kind=next;
    const native=kind==='unicode', ascii=kind==='itrans';
    iso.setAttribute('aria-pressed',String(kind==='iso'));
    it.setAttribute('aria-pressed',String(ascii));
    unicode.setAttribute('aria-pressed',String(native));
    box.toggleAttribute('data-itrans',ascii);
    box.toggleAttribute('data-unicode',native);
    byId('presets').toggleAttribute('data-unicode',native);
    box.lang=native ? 'und' : 'und-Latn';
    box.setAttribute('aria-describedby',native ? 'unicodeHint latinNote' :
      ascii ? 'itransTips itransHint latinNote' : 'latinHint latinNote');
    box.placeholder=native ? 'Type or paste script text, e.g. മഴ, कि, தமிழ்' :
      ascii ? 'Try ki, mazha or shrI' : 'Try ki, maḻa or śrī';
    byId('itransTips').hidden=byId('itransHint').hidden=!ascii;
    byId('latinHint').hidden=kind!=='iso';
    byId('unicodeHint').hidden=!native;
    byId('endingsControl').hidden=toggle.hidden=native;
    if (native) {
      panel.hidden=true;
      toggle.setAttribute('aria-expanded','false');
    } else {
      toggle.textContent=ascii ? 'ITRANS keys' : 'Special letters';
      buildKeys();
    }
    examples();
    readBrahmi(input.value);
    const last=previous.get(scheme());
    if (!native && last && latinCodec.encode(last,mode.checked,scheme()).text===input.value) {
      box.value=last;
      size();
    }
    if (focus) {
      box.focus({preventScroll:true});
      box.select();
    }
    updateChoices();
  }
  iso.addEventListener('click',()=>changeScheme('iso'));
  it.addEventListener('click',()=>changeScheme('itrans'));
  unicode.addEventListener('click',()=>changeScheme('unicode'));
  box.addEventListener('compositionstart',()=>{composing=true;});
  box.addEventListener('input',event=>{ if (!composing && !event?.isComposing) convert(); });
  box.addEventListener('compositionend',()=>{composing=false;convert();});
  for (const control of [mode,longEO]) control.addEventListener('change',()=>{
    if (kind!=='unicode' && (box.value || !input.value)) convert();
  });
  function clearText(focus) {
    previous.clear();
    box.value='';
    convert();
    focus.focus({preventScroll:true});
  }
  clear.addEventListener('click',()=>clearText(box));
  clearPreview.addEventListener('click',()=>clearText(input));
  toggle.addEventListener('click',()=>{
    panel.hidden=!panel.hidden;
    toggle.setAttribute('aria-expanded',String(!panel.hidden));
  });
  function buildKeys() {
    const ascii=kind==='itrans';
    keys.replaceChildren();
    keys.toggleAttribute('data-itrans',ascii);
    const groups=ascii ? ['A I U E O','~N ~n T D N sh Sh','L zh R nx','M H .N .h','R^i R^I L^i L^I']
                       : ['ā ī ū ē ō','ṅ ñ ṭ ḍ ṇ ś ṣ','ḷ ḻ ṟ ṉ','ṁ ḥ m̃','r̥ r̥̄ l̥ l̥̄'];
    for (const group of groups) {
      const span=document.createElement('span');
      for (const value of group.split(' ')) {
        const key=document.createElement('button');
        key.type='button';
        key.textContent=value;
        key.setAttribute('aria-label','Insert '+value);
        key.addEventListener('mousedown',e=>e.preventDefault());
        key.addEventListener('click',()=>{
          box.focus({preventScroll:true});
          box.setRangeText(value,box.selectionStart,box.selectionEnd,'end');
          convert();
        });
        span.append(key);
      }
      keys.append(span);
    }
  }
  function init() {
    buildKeys();
    updateChoices=installRelatedLetters(box,scheme,convert);
  }
  return {readBrahmi,init,fontChanged,get mode(){return kind;},
          restoreMode:next=>changeScheme(next,false)};
})();
