"""Check the rendered glyphs produced by the built page's transliterator."""
import argparse
from io import BytesIO
import json,subprocess
from verify import face,TTFont
from profiles import FAMILIES,OUT,ROOT,render_as_text
from verify_malayalam import reference,shape_function
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--apple',action='store_true',help='Also compare against macOS Core Text with hb-shape')
apple=parser.parse_args().apple
cases = [
    ('ki','കി'),('ka','ക'),('k','ക്'),('maḻa','മഴ'),('ravi','രവി'),('lipi','ലിപി'),
    ('sa','സ'),('śa','ശ'),('ṣa','ഷ'),
    ('s','സ്'),('ś','ശ്'),('ṣ','ഷ്'),('r','ര്'),('r.h','ര്',True),
    ('bhar gō','ഭർ ഗോ',True),('bhar:gō','ഭർഗോ',True),
    ('bhar:: gō','ഭർ ഗോ'),('bhar::gō','ഭർഗോ'),
    ('ṇ:: n:: r:: l:: ḷ:: k:: m:: y:: ḻ::','ൺ ൻ ർ ൽ ൾ ൿ ൔ ൕ ൖ'),
    ('bhārata','ഭാരത'),('śrī','ശ്രീ'),('kṣētra','ക്ഷേത്ര'),('namaskāraṁ','നമസ്കാരം'),
    ('malayāḷaṁ','മലയാളം'),('tamiḻ','തമിഴ്'),('hindī','ഹിന്ദീ'),('telugu','തെലുഗു'),
    ('rāmaḥ','രാമഃ'),('saṁskr̥taṁ','സംസ്കൃതം'),('kēraḷam','കേരളം',True),
    ('avan','അവൻ',True),('malayāḷam','മലയാളം',True)]
js = """
const fs = require('node:fs'), vm = require('node:vm');
const html=fs.readFileSync('Indic-Brahmi.html','utf8');
const codec=vm.runInNewContext(html.slice(html.indexOf('const mappings ='),html.indexOf('const latinInput ='))+'\\nlatinCodec');
const results=JSON.parse(fs.readFileSync(0,'utf8')).map(([s,_,ml])=>{
    const expected=codec.encode(s,ml).text;
    const ascii=codec.decode(expected,ml,'itrans');
    if (ascii===null || codec.encode(ascii,ml,'itrans').text!==expected) throw Error(s);
    return expected;
});
console.log(JSON.stringify(results));
"""
strings=json.loads(subprocess.check_output(['node','-e',js],cwd=ROOT,text=True,input=json.dumps(cases)))
native=shape_function(reference())
ml=shape_function((OUT/'Malayalam-Brahmi.ttf').read_bytes())
for (iso,expected,*_),s in zip(cases,strings,strict=True):
    assert render_as_text('Malayalam-Brahmi',s)==expected,(iso,expected)
    assert native(expected)==ml(s),(iso,expected)
for name,expected in [('Malayalam','കി'),('Telugu','కి'),('Nagari','कि'),('Tamil','கி'),('Kannada','ಕಿ')]:
    assert render_as_text(name+'-Brahmi',strings[0])==expected
print(f'ISO and ITRANS to Malayalam passed. All {len(cases)} spellings matched the reference font in glyphs and metrics.')
for name in FAMILIES:
    desktop=OUT/(name+'.ttf')
    hb=face(desktop.read_bytes())
    web=TTFont(desktop.with_suffix('.woff2'))
    web.flavor=None
    dest=BytesIO()
    web.save(dest)
    woff=face(dest.getvalue())
    if not apple:
        for s in strings:assert hb(s)==woff(s),(name,s,'web')
        continue
    core=subprocess.check_output(['hb-shape','--no-glyph-names','--shapers=coretext','--output-format=json',str(desktop)],text=True,input='\n'.join(strings)+'\n')
    for s,line in zip(strings,core.splitlines(),strict=True):
        result=hb(s)
        assert result==woff(s),(name,s,'web')
        ct=json.loads(line)
        assert [int(g['g']) for g in ct]==[p[0] for p in result[1]],(name,s,'glyphs')
        assert abs(sum(g['ax'] for g in ct)-result[0])<=1,(name,s,'advance')
print(f'All {len(cases)*len(FAMILIES)} Latin sample and font combinations agreed across desktop and decoded web fonts.')
if apple:print('Core Text and HarfBuzz matched glyph IDs and total advances within one design unit for all these samples.')
