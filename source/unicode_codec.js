// Script conversion is separate from shaping. Both sides of every unit hold
// actual text, so a change of display font never rewrites the Brahmi source.
function makeUnicodeCodec(data) {
  const {profiles,virama:H,pulli:P}=data;
  const consonants=new Set(data.consonants), vowels=new Set(data.vowels);
  const signs=new Set(data.signs), marks=new Set(data.signs+data.marks+H+P);
  const a=Array.from(data.vowels)[0];
  const brahmi=/[\u{11000}-\u{1107f}]/u;

  // Prefer the longest spelling. This covers decomposed vowel signs, stacks,
  // legacy chillu sequences and letters written with a length mark.
  function lookup() {
    const keys=new Map();
    let longest=0;
    function add(native,b) {
      if (!native) return;
      for (const word of [native,native.normalize('NFC'),native.normalize('NFD')]) {
        if (!keys.has(word)) keys.set(word,b);
        longest=Math.max(longest,word.length);
      }
    }
    function read(text,i) {
      for (let n=Math.min(longest,text.length-i);n>0;--n) {
        const u=text.slice(i,i+n);
        if (keys.has(u)) return {u,b:keys.get(u)};
      }
    }
    function initials() {
      return new Set(Array.from(keys.keys(),s=>String.fromCodePoint(s.codePointAt(0))));
    }
    return {add,read,initials};
  }
  const compiled=new Map();
  function prepare(font) {
    if (compiled.has(font)) return compiled.get(font);
    const p=profiles[font];
    if (!p) return null;
    const reverse=lookup(), dependent=lookup(), shared=new Set();
    const unsupported=new Set([...consonants,...vowels].filter(c=>!(c in p.map)));
    for (const [u,b] of Object.entries(p.aliases)) reverse.add(u,b);
    for (const [b,u] of Object.entries(p.finals)) reverse.add(u,b);
    for (const [c,u] of Object.entries(p.joins)) reverse.add(u,H+c);
    // The maps use the ordinary AA, LLA, decimal digits and virama first.
    // Do not guess a voiced/aspirated Tamil stop from the shared letter.
    for (const [b,u] of Object.entries(p.map)) {
      if (p.linear && signs.has(b)) continue;
      if (consonants.has(b) && b!=='𑁵') {
        const existing=reverse.read(u,0);
        if (existing?.u===u && existing.b!==b) shared.add(u);
      }
      reverse.add(u,b);
    }
    if (p.linear) {
      if (p.explicit) dependent.add(p.map[a],'');
      for (const b of signs) dependent.add(p.map[b] || b,b);
    }
    const clusters=p.code==='Mtei' || Object.keys(p.joins).length>0;
    const info={...p,reverse,dependent,shared,unsupported,clusters};
    compiled.set(font,info);
    return info;
  }
  function render(font,text) {
    const p=prepare(font);
    const units=[], kept=new Set(), shared=new Set();
    if (!p) return {text,units,kept,shared,unavailable:font!=='Brahmi'};
    const src=Array.from(text);
    const known=c=>consonants.has(c) && !p.unsupported.has(c);
    const map=c=>p.map[c] ?? c;
    const stop=c=>c===H || c===P;
    function emit(b,u) {
      if (brahmi.test(u)) for (const c of u) if (brahmi.test(c)) kept.add(c);
      if (p.shared.has(u)) shared.add(u);
      units.push({b,u});
    }
    for (let i=0;i<src.length;) {
      const start=i,c=src[i++],next=src[i];
      // The optional śrī joiner belongs only to the Brahmi spelling. Attach
      // it to the previous unit so editing a native suffix preserves it.
      if (c==='\u200d' && src.slice(start-4,start).join('')==='𑀰𑁆𑀭𑀻') {
        units[units.length-1].b+=c;
      } else if (p.unsupported.has(c) && (!p.linear || consonants.has(c))) {
        while (marks.has(src[i])) ++i;
        const untouched=src.slice(start,i).join('');
        emit(untouched,untouched);
      } else if (p.linear && known(c)) {
        // Alphabets such as Ol Chiki spell out vowels. A bare consonant
        // with a virama has no following vowel in the target script.
        if (signs.has(next) || stop(next)) {
          emit(c+next,map(c)+map(next));
          ++i;
        } else emit(c,map(c)+(p.explicit ? map(a) : ''));
      } else if (p.code==='Mlym' && next===P && p.finals[c+P]) {
        emit(c+P,p.finals[c+P]);
        ++i;
      } else if (known(c) && src[i]===H && known(src[i+1]) && p.clusters) {
        // Joined consonants can require a different sign from a final
        // virama, a subjoined letter, or a dedicated medial.
        let joined=map(c), plain=joined, usePlain=false;
        while (src[i]===H && known(src[i+1])) {
          const n=src[i+1], form=p.joins[n];
          if (form===null) usePlain=true;
          plain+=map(H)+map(n);
          joined+=form ?? (map(H)+map(n));
          i+=2;
        }
        if (stop(src[i])) {
          if (p.noTerminal) usePlain=true;
          plain+=map(src[i]);
          joined+=map(src[i++]);
        }
        emit(src.slice(start,i).join(''),usePlain ? plain : joined);
      } else if (stop(next) && p.finals[c+next]) {
        emit(c+next,p.finals[c+next]);
        ++i;
      } else {
        // Preserve an isolated cancellation mark if there is no target sign.
        emit(c,map(c) || c);
      }
    }
    return {text:units.map(x=>x.u).join(''),units,kept,shared};
  }

  // Index the real native spellings, including decomposed signs. Unicode
  // input can contain more than one script and is independent of the output
  // font. Shared signs use the longest matching spelling in profile order.
  let readers;
  function readAny(text,i,c) {
    if (!readers) {
      readers=new Map();
      for (const name of Object.keys(profiles)) {
        const profile=prepare(name);
        for (const first of profile.reverse.initials()) {
          if (!readers.has(first)) readers.set(first,[]);
          readers.get(first).push(profile);
        }
      }
    }
    let best;
    for (const profile of readers.get(c) || []) {
      const match=profile.reverse.read(text,i);
      if (match && (!best || match.u.length>best.match.u.length)) best={profile,match};
    }
    return best;
  }
  function parse(font,text,previous=null,bounds=null) {
    const auto=font===null, fixed=auto ? null : prepare(font);
    const units=[], kept=new Set(), shared=new Set();
    if (!auto && !fixed) return {text,units,kept,shared,unavailable:font!=='Brahmi'};
    for (let i=0;i<text.length;) {
      const c=String.fromCodePoint(text.codePointAt(i));
      const detected=auto ? readAny(text,i,c) : null;
      const p=detected?.profile || fixed;
      const found=detected?.match || fixed?.reverse.read(text,i);
      if (!found) {
        if (!brahmi.test(c) && /[^\x00-\x7f]/u.test(c) && /[\p{L}\p{M}\p{N}]/u.test(c) &&
            !/[\p{Script=Latin}\p{Script=Inherited}]/u.test(c)) kept.add(c);
        units.push({u:c,b:c});
        i+=c.length;
        continue;
      }
      let {u,b}=found;
      if (p.shared.has(u)) shared.add(u);
      i+=u.length;
      // Distinguish an explicit cancellation before a consonant from a
      // joining sign. For example Tulu-Tigalari uses two different marks.
      if (p.clusters && (b===H || (p.finals[b] && b.endsWith(H)))) {
        const next=p.reverse.read(text,i)?.b;
        if (consonants.has(next) && (p.finals[b] || p.joins[next])) {
          b=b.slice(0,-H.length)+P;
        }
      }
      if (p.linear && consonants.has(b)) {
        const vowel=p.dependent.read(text,i);
        if (vowel) {
          b+=vowel.b;
          u+=vowel.u;
          i+=vowel.u.length;
        } else if (p.explicit) b+=H;
      }
      units.push({b,u});
    }
    // Preserve the original spelling in unchanged portions of an edited
    // projection. For example editing a Tamil suffix must not turn ga into ka.
    if (previous) {
      let i=0, j=units.length-1, k=previous.length-1;
      let left=bounds?.left ?? Infinity, right=bounds?.right ?? Infinity;
      while (i<=j && i<=k && units[i].u===previous[i].u && units[i].u.length<=left) {
        if (brahmi.test(previous[i].b)) units[i].b=previous[i].b;
        left-=units[i].u.length;
        ++i;
      }
      while (j>=i && k>=i && units[j].u===previous[k].u && units[j].u.length<=right) {
        if (brahmi.test(previous[k].b)) units[j].b=previous[k].b;
        right-=units[j].u.length;
        --j;
        --k;
      }
    }
    return {text:units.map(x=>x.b).join(''),units,kept,shared};
  }
  const parseUnicode=(text,previous,bounds)=>parse(null,text,previous,bounds);
  return {profiles,render,parse,parseUnicode};
}
