// ITRANS 6 Unicode letter codes. An entry can expand into several sounds.
// The first spelling for each shared letter is used when changing schemes.
const itrans = (() => {
  const codes=new Map(), preferred=new Map();
  function add(keys,spellings) {
    const names=spellings.split(' ');
    for (const name of names) codes.set(name,keys.split(' '));
    if (!keys.includes(' ')) preferred.set(keys,names[0]);
  }
  for (const key of 'a i u e o ai au k kh g gh j jh t th d dh n p ph b bh m y r l s h'.split(' ')) add(key,key);
  add('ā','A aa'); add('ī','I ii'); add('ū','U uu'); add('ē','E ee'); add('ō','O oo');
  add('r̥','R^i RRi Rri'); add('r̥̄','R^I RRI'); add('l̥','L^i LLi Lli'); add('l̥̄','L^I LLI');
  add('ṅ','~N N^'); add('c','ch c'); add('ch','Ch chh'); add('ñ','~n JN');
  add('ṭ','T'); add('ṭh','Th'); add('ḍ','D'); add('ḍh','Dh'); add('ṇ','N');
  add('v','v w'); add('ś','sh'); add('ṣ','Sh shh S'); add('ḷ','L ld');
  add('ḻ','zh'); add('ṟ','R'); add('ṉ','nx');
  add('ṁ','M .n .m'); add('m̃','.N'); add('ḥ','H');
  add('k ṣ','x'); add('j ñ','dny jny jnj GY'); add('ś r ī','SRI');
  add('ō ṁ','OM AUM');
  add('.h','.h'); add('।','|'); add('॥','||');
  // Unsupported non-Brahmi signs stay literal as a unit, including the dot.
  for (const name of ['.a','.D','.Dh','.s','.ds','.c','.au']) codes.set(name,null);
  const longest=Math.max(...Array.from(codes.keys(),s=>s.length));
  function match(text,i) {
    for (let n=Math.min(longest,text.length-i);n>0;n--) {
      const word=text.slice(i,i+n);
      if (codes.has(word)) return word;
    }
    return '';
  }
  function tokens(text,longEO) {
    const result=[];
    for (let i=0;i<text.length;) {
      const word=match(text,i);
      const raw=word || String.fromCodePoint(text.codePointAt(i));
      const sounds=codes.get(word);
      const start=i;
      i+=raw.length;
      if (raw==='_' && result.length && codes.has(result[result.length-1].raw) && match(text,i)) continue;
      if (!sounds) {
        // Leave pasted non-ASCII text intact, even if it resembles an ISO key.
        result.push({raw,start,key:raw===':' ? ':' : /[\p{L}\p{M}]/u.test(raw) ? '?' : raw});
        continue;
      }
      for (let key of sounds) {
        if (longEO && (key==='e' || key==='o')) key=key==='e'?'ē':'ō';
        result.push({raw,key,start});
      }
    }
    return result;
  }
  function spell(parts) {
    // Disambiguate only at boundaries where the scanner would take a longer
    // token. In particular, s + h, k + h and a + i can be separate letters.
    const out=[];
    let prefix='';
    for (let i=parts.length-1;i>=0;i--) {
      const ascii=preferred.get(parts[i]) ?? parts[i];
      const joined=match(ascii+prefix,0);
      const value=joined.length>ascii.length && joined!=='OM' ? ascii+'_' : ascii;
      out.push(value);
      prefix=(value+prefix).slice(0,longest);
    }
    return out.reverse().join('');
  }
  // Expose every spelling of an individual letter, keeping aliases in order.
  // Whole words and compound shortcuts such as SRI and x are separate units.
  const letters=new Map();
  for (const [code,sounds] of codes) if (sounds?.length===1) letters.set(code,sounds[0]);
  return {tokens,spell,letters};
})();
