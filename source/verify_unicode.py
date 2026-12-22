"""Compare the live browser codec with the font compiler's reference spellings."""
import json
import subprocess

from profiles import (ROOT, FAMILIES, CONS, MOD, IV, DV, H, PULLI, SAMPLES,
                      ASSIGNED, encode, render_as_text)
from mapping import CHILLU
from verify_malayalam import WORDS

# Run the generated JavaScript with the data the user actually receives.
js = r"""
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8');
const codec=vm.runInNewContext(html.slice(html.indexOf('function makeUnicodeCodec('),
  html.indexOf('const unicodeView='))+'\nscriptCodec');
const {sources,profiles,mal}=JSON.parse(fs.readFileSync(0,'utf8'));
assert.deepEqual(Object.keys(codec.profiles),Object.keys(profiles));
let total=0, reversible=0;
for (const [name,expected] of Object.entries(profiles)) {
  assert.equal(codec.render(name,'𑀰𑁆𑀭𑀻\u200d').text,codec.render(name,'𑀰𑁆𑀭𑀻').text,name);
  assert.equal(codec.render(name,'a\u200db').text,'a\u200db',name);
  assert.equal(expected.length,sources.length);
  sources.forEach((b,i)=>{
    const u=codec.render(name,b).text;
    assert.equal(u,expected[i],name+' forward '+b);
    assert(!/[\ue000-\uf8ff]/u.test(u));
    const canonical=codec.parse(name,u).text;
    assert.equal(codec.parseUnicode(u).text,canonical,name+' input recognition '+u);
    const again=codec.render(name,canonical).text;
    assert.equal(again.normalize('NFC'),u.normalize('NFC'),name+' reverse '+b+' via '+u+' → '+canonical);
    ++total;
    if (canonical===b) ++reversible;
  });
}
for (const [u,b] of mal) {
  for (const spelling of [u,u.normalize('NFD')]) {
    assert.equal(codec.parse('Malayalam-Brahmi',spelling).text,b,u);
    assert.equal(codec.parseUnicode(spelling).text,b,u);
  }
  assert.equal(codec.render('Malayalam-Brahmi',b).text,u);
}
for (const [name,source,target] of [
  ['Tamil-Brahmi','க','𑀓'],['Assamese-Brahmi','ৰৱ','𑀭𑀯'],
  ['Nagari-Brahmi','कि','𑀓𑀺'],['Kannada-Brahmi','ಕಿ','𑀓𑀺'],['Telugu-Brahmi','కి','𑀓𑀺'],
  ['Malayalam-Brahmi','ന്\u200d','𑀦𑁰'],['Malayalam-Brahmi','ഭർ ഗോ','𑀪𑀭𑁰 𑀕𑁄'],
  ['Malayalam-Brahmi','൦൧൨൩൪൫൬൭൮൯','𑁦𑁧𑁨𑁩𑁪𑁫𑁬𑁭𑁮𑁯'],
  ['Malayalam-Brahmi','ൎ X 👋\nകി','ൎ X 👋\n𑀓𑀺'],
]) assert.equal(codec.parse(name,source).text,target);
assert(codec.render('Kodava-Brahmi','𑀓').unavailable);
assert.equal(codec.render('Kodava-Brahmi','𑀓').text,'𑀓');
assert.equal(codec.render('Brahmi','𑀓').text,'𑀓');
assert.equal(codec.parseUnicode('കി कि கி\n𑀓𑀺 কি కి ಕಿ').text,'𑀓𑀺 𑀓𑀺 𑀓𑀺\n𑀓𑀺 𑀓𑀺 𑀓𑀺 𑀓𑀺');
assert.equal(codec.parseUnicode('ৰৱ র').text,'𑀭𑀯 𑀭');
console.log('Unicode conversion passed for '+Object.keys(profiles).length+' script profiles. All '+total+
  ' test spellings matched the compiler and survived a native text round trip. '+reversible+
  ' recovered the original Brahmi sequence directly. The others used canonical alternatives.');
"""

def main():
    native=WORDS+SAMPLES+list(CHILLU.values())+['ഭർ ഗോ','ഭർഗോ','ര്','ർ','കു','കൗ','ക്ഷ്മി',
        'നമസ്കാരം\n\nമലയാളം ൧൨൩!','കി & 😀\nശ്രീ']
    # Whole syllables include both mapped and preserved characters.
    sources=list(dict.fromkeys([*IV,*MOD,*[x for x in ASSIGNED if x not in (H,PULLI) and x not in DV],
        *(c+t for c in CONS for t in ['',H,PULLI]+DV+MOD),
        *(c+H+d for c in CONS for d in CONS),*(encode(word) for word in SAMPLES),
        encode('ഭർ ഗോ'),encode('ഭർഗോ'),'a? 🪷 123\n\n\t','࿗','࿗ 𑀓𑀺 ࿗']))
    profiles={}
    for family,(_,sc,_) in FAMILIES.items():
        if sc in ('Brah','Qaaa'):
            continue
        profiles[family]=render_as_text(family,'\n\v'.join(sources)).split('\n\v')
    payload=dict(sources=sources,profiles=profiles,mal=[(s,encode(s)) for s in native])
    subprocess.run(['node','-e',js],cwd=ROOT,input=json.dumps(payload,ensure_ascii=False),text=True,check=True)
    print(f'Malayalam Unicode passed for {len(WORDS)} words, all {len(CHILLU)} chillus and additional samples, including decomposed input.')


if __name__=='__main__':
    main()
