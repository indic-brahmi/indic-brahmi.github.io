// Work in Latin input offsets. The comparison grid and document always receive
// the ordinary, fully encoded Brahmi text after a spelling is chosen.
function installRelatedLetters(box,scheme,convert) {
  const row=byId('relatedRow'), list=byId('related'), label=byId('sampleLabel');
  const groups=new Map(), spellings=new Map();
  for (const group of [
    'a ā ai au','i ī','u ū','e ē','o ō','k kh','g gh','c ch','j jh',
    't th ṭ ṭh','d dh ḍ ḍh','n ṇ ṉ ṅ ñ','p ph','b bh','m ṁ m̃',
    'r ṟ r̥ r̥̄','l ḷ ḻ l̥ l̥̄','s ś ṣ','h ḥ','v','y'
  ]) {
    const keys=group.split(' ');
    for (const key of keys) groups.set(key,keys);
  }
  for (const [code,key] of itrans.letters) {
    if (!spellings.has(key)) spellings.set(key,[]);
    spellings.get(key).push(code);
  }
  const codec=latinCodec, endings=byId('mlEndings');
  const half=byId('halfLetters'), chillu=byId('chilluLetters');
  const stop=t=>t.start+t.raw.length;
  function variants(token,ascii) {
    const result=[];
    for (const sound of groups.get(token.key) || []) {
      for (let code of ascii ? spellings.get(sound) || [] : [sound]) {
        if (token.nasal) code=(code+'\u0303').normalize('NFC');
        result.push({code,sound});
      }
    }
    return result;
  }

  function alternatives(text,items,left,right,mode,ml,showChillu) {
    // Offer completions at a word boundary without taking over a:i or r::.
    const prefix=left===right && text.slice(0,left).match(/(?:^|[\s(\[࿗\u200d])(:[a-z]*)$/iu)?.[1];
    if (prefix) {
      const normal=[];
      for (const [code,glyph] of shortcuts) {
        if (code.startsWith(prefix.toLowerCase())) normal.push({code,glyph,caret:code.length,active:false});
      }
      if (normal.length) return {start:left-prefix.length,end:left,raw:prefix,normal,halves:[],chillus:[]};
    }
    if (mode==='unicode') return;
    const ascii=mode!=='iso';
    const pos=left===right && left>0 && !/\s/u.test(text[left-1]) ? left-1 : left;
    let i=items.findIndex(t=>t.start<=pos && pos<stop(t));
    if (i<0) return;
    const current=items[i];
    // A compound shortcut (e.g. SRI) has several sounds at the same offset.
    // Only offer edits of complete, independently addressable letters.
    const single=t=>t && (!ascii || itrans.letters.has(t.raw));
    const consonant=t=>single(t) && codec.consonant(t.key);
    function suffix(j) {
      const base=items[j], next=items[j+1];
      if (!consonant(base) || !next || stop(base)!==next.start) return false;
      return (single(next) && codec.vowel(next.key)) || next.key==='.h' || next.key==='::' ||
        (ml && next.key===':' && codec.autoChillu(base.key) && codec.consonant(items[j+2]?.key));
    }
    // Treat the vowel or explicit ending as part of this syllable even if
    // the cursor is on the suffix. Never replace text across a word boundary.
    if (i && suffix(i-1)) --i;
    const base=items[i], tail=suffix(i) ? items[i+1] : null;
    const vowel=tail && codec.vowel(tail.key) ? tail : null;
    const following=items[i+(tail ? 2 : 1)];
    let start=base.start;
    const end=stop(tail || base);
    if (right>end) return;
    const normal=[], halves=[], chillus=[];
    const normalized=s=>ascii ? s : s.toLowerCase().normalize('NFC');
    function add(dest,code,glyph,caret=code.length) {
      if (!glyph) return;
      const active=normalized(code)===normalized(text.slice(start,end));
      dest.push({code,glyph,active,caret});
    }
    function ordinary(code,sound) {
      const glyph=sound==='.h' ? codec.virama : codec.encode(code,false,mode).text;
      add(normal,code,glyph);
    }
    if (!single(base)) {
      // Unfinished ITRANS codes such as ~, z and R^.
      if (base.raw==='^' && start && /[RL]/.test(text[start-1])) --start;
      const prefix=text.slice(start,end);
      for (const [code,sound] of itrans.letters) {
        if (code.startsWith(prefix) && codec.letter(sound)) ordinary(code,sound);
      }
    } else if (!consonant(base)) {
      for (const {code,sound} of variants(base,ascii)) ordinary(code,sound);
    } else {
      const onVowel=current===vowel;
      if (onVowel) {
        // Preview the actual dependent sign on its consonant, e.g. go → gō.
        for (const {code,sound} of variants(vowel,ascii)) {
          if (codec.vowel(sound)) ordinary(base.raw+code,sound);
        }
      }
      const final=!following || !/[\p{L}\p{M}]/u.test(following.key);
      for (const {code,sound} of variants(base,ascii)) {
        if (!codec.consonant(sound)) {
          if (!onVowel && !vowel) ordinary(code,sound);
          continue;
        }
        const letter=codec.letter(sound);
        const automatic=ml && final && (codec.autoChillu(sound) ||
          (sound==='m' && codec.vowel(items[i-1]?.key)));
        if (!onVowel) {
          // Keep the vowel of a word when changing just its initial consonant.
          const full=code+(vowel ? vowel.raw : ascii && final && !automatic ? '' : 'a');
          const caret=vowel && right<=stop(base) ? code.length : full.length;
          add(normal,full,codec.encode(full,false,mode).text,caret);
        }
        // Disambiguate a half consonant from an aspirate or automatic chillu.
        const force=ascii || automatic || (following?.key==='h' && codec.consonant(sound+'h'));
        add(halves,code+(force ? '.h' : ''),letter+codec.virama);
        if (showChillu && codec.chillu(sound)) add(chillus,code+'::',letter+codec.pulli);
      }
    }
    if (!normal.length || (!halves.length && normal.length===1 && normal[0].active)) return;
    return {start,end,raw:text.slice(start,end),normal,halves,chillus};
  }

  let composing=false, cache=null;
  function hide() {
    row.hidden=true;
    label.textContent='Try';
    for (const group of [list,half,chillu]) group.replaceChildren();
    cache=null;
  }
  function refresh(items) {
    if (items===null || composing) return hide();
    const text=box.value, left=box.selectionStart, right=box.selectionEnd, mode=scheme();
    const font=family.value, ml=endings.checked;
    if (cache?.text===text && cache.mode===mode) {
      if (cache.left===left && cache.right===right && cache.font===font && cache.ml===ml) return;
      items=cache.items;
    }
    items=items || (mode==='unicode' ? [] : codec.tokens(text,mode));
    cache={text,mode,left,right,font,ml,items};
    const target=alternatives(text,items,left,right,mode,ml,ml || font==='Malayalam-Brahmi');
    row.hidden=!target;
    label.textContent=target ? 'Samples' : 'Try';
    for (const group of [list,half,chillu]) group.replaceChildren();
    if (!target) return;
    row.toggleAttribute('data-itrans',mode!=='iso');
    byId('halfLabel').hidden=half.hidden=!target.halves.length;
    byId('chilluLabel').hidden=chillu.hidden=!target.chillus.length;
    function render(group,{code,glyph,active,caret}) {
      const button=document.createElement('button');
      button.type='button';
      button.dataset.code=code;
      button.setAttribute('aria-pressed',String(active));
      button.title=(active ? 'Keep '+code : 'Replace '+target.raw+' with '+code)+' · '+font;
      button.setAttribute('aria-label',button.title);
      const letter=document.createElement('span'), latin=document.createElement('span');
      letter.lang='und-Brah';
      letter.style.fontFamily='"'+font+'", serif';
      letter.textContent=glyph;
      latin.textContent=code;
      button.append(letter,latin);
      button.addEventListener('mousedown',event=>event.preventDefault());
      button.addEventListener('click',()=>{
        if (composing || box.value!==text || scheme()!==mode) return;
        box.focus({preventScroll:true});
        if (active) box.setSelectionRange(target.end,target.end);
        else {
          box.setRangeText(code,target.start,target.end,'end');
          if (caret!==code.length) box.setSelectionRange(target.start+caret,target.start+caret);
        }
        convert();
      });
      group.append(button);
    }
    for (const option of target.normal) render(list,option);
    for (const option of target.halves) render(half,option);
    for (const option of target.chillus) render(chillu,option);
  }
  for (const type of ['focus','select','selectionchange','keyup','click','pointerup']) {
    box.addEventListener(type,()=>{if (box.ownerDocument.activeElement===box) refresh();});
  }
  box.addEventListener('compositionstart',()=>{composing=true;hide();});
  box.addEventListener('compositionend',()=>{composing=false;refresh();});
  family.addEventListener('change',()=>{if (cache) refresh();});
  return refresh;
}
