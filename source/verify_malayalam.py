"""Compare Brahmi input and the reference Malayalam font at the glyph and metric level."""
from io import BytesIO
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from base64 import b64decode
import argparse
import json
import re
import subprocess
import unicodedata
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from malayalam import BR, HERE, STEM, FAMILY, reference, clusters
from mapping import CHILLU, CONSONANTS, SIGNS, TENS, PRODUCTS, VOWELS, VIR, encode

WORDS="""കി മലയാളം കേരളം മഴ പഴം കൊച്ചി ബ്രാഹ്മി അക്ഷരം കിളി കോഴിക്കോട് ക്ഷേത്രം തൃശ്ശൂർ നമസ്കാരം
മലയാളത്തിൽ എഴുതാം ഇന്ന് പെയ്യുന്നു മലയാളഭാഷ കാക്ക പുഴ ഒഴുകുന്നു പ്രകൃതി ശബ്ദം
ഞാൻ ഞാൻതന്നെ പച്ചക്കറി അമ്മ കണ്ണൂർ കണ്ണൻ പുസ്തകം ശ്രീ സ്ത്രീ സ്വാതന്ത്ര്യം നാളെ നന്ദി
മലയാളത്തിന്റെ അച്ഛൻ ഇന്ത്യ നമ്മുടെ സ്നേഹം കത്ത് എന്താണ് സ്വാഗതം മരങ്ങൾ മാമ്പഴം കോഴിക്കോട്
വാക്കുകൾ തിരുവനന്തപുരം അക്ഷരങ്ങൾ അഴക് വീട് പൂവ് വൃക്ഷം സംസ്കൃതം വിദ്യാലയം
വെള്ളം പെൺകുട്ടി ജന്മം വിദ്യാർത്ഥി നക്ഷത്രം വാക്ക് ആശംസകൾ കമ്പ്യൂട്ടർ ശാസ്ത്രം""".split()
EXAMPLES=[
    ('𑀓𑀺','കി'), ('𑀫𑀵','മഴ'), ('𑀓𑁂𑀭𑀴𑀁','കേരളം'), ('𑀫𑀮𑀬𑀸𑀴𑀁','മലയാളം'),
    ('𑀓𑁆𑀱𑁂𑀢𑁆𑀭𑀁','ക്ഷേത്രം'), ('𑀓𑁴𑀘𑁆𑀘𑀺','കൊച്ചി'), ('𑀓𑁄𑀵𑀺𑀓𑁆𑀓𑁄𑀝𑁆','കോഴിക്കോട്'),
    ('𑀦𑁰','ൻ'), ('𑀦𑁆','ന്'), ('𑀓𑁆𑀓𑀺','ക്കി'), ('𑀰𑁆𑀭𑀻','ശ്രീ')
]
ENDINGS=['']+list(SIGNS+'്ംഃ')
def shape_function(blob):
    font=hb.Font(hb.Face(blob))
    order=TTFont(BytesIO(blob)).getGlyphOrder()
    def shape(s):
        buf=hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        buf.language='und'
        hb.shape(font,buf)
        return tuple((order[i.codepoint].removesuffix('.br'),p.x_advance,p.y_advance,p.x_offset,p.y_offset)
                     for i,p in zip(buf.glyph_infos,buf.glyph_positions,strict=True))
    return shape

SHRI='𑀰𑁆𑀭𑀻'
JOINED=SHRI+'\u200d'
LIGATURE=(('shriMlym',1503,0,0,0),)

def coretext(ref_data, dest, examples):
    def get(path, strings):
        res=subprocess.run(['hb-shape','--shapers=coretext','--output-format=json',str(path)],
                           input='\n'.join(strings)+'\n',text=True,capture_output=True,check=True)
        return [tuple((i['g'].removesuffix('.br'),i['ax'],i['ay'],i['dx'],i['dy']) for i in json.loads(row))
                for row in res.stdout.splitlines()]
    with TemporaryDirectory() as td:
        ref=Path(td)/'ref.ttf'
        ref.write_bytes(ref_data)
        rows=get(ref,examples)
        alt=get(dest,[encode(s) for s in examples])
        assert len(rows)==len(alt)==len(examples)
        for s,a,b in zip(examples,rows,alt,strict=True):
            assert a==b and all(i[0]!='.notdef' for i in b),(s,a,b)
        assert get(dest,[JOINED,SHRI+JOINED])==[LIGATURE,get(dest,[SHRI])[0]+LIGATURE]
    print(f'Core Text via hb-shape, {len(examples):,} examples passed.')

def run(directory,deep=False,apple=False):
    path=directory/(STEM+'.ttf')
    ttf=path.read_bytes()
    woff2=(directory/(STEM+'.woff2')).read_bytes()
    original=reference()
    make_ml=shape_function(original)
    make_br=shape_function(ttf)
    assigned={i for i in range(0x11000,0x11080) if unicodedata.name(chr(i),'').startswith('BRAHMI ')}
    assert len(assigned)==115
    for blob in (ttf,woff2):
        font=TTFont(BytesIO(blob),checkChecksums=2,recalcTimestamp=False)
        for tag in font.reader.keys():
            _=font[tag]
        assert font['name'].getDebugName(1)==FAMILY
        assert 'SIL OPEN FONT LICENSE' in font['name'].getDebugName(13)
        assert set(font.getBestCmap()) >= assigned
        # One outline with two counters. No character is assigned to the ligature.
        joined=font['glyf']['shriMlym']
        assert joined.numberOfContours==3
        assert 'shriMlym' not in font.getBestCmap().values()
        # The left and middle strokes of ശ keep their exact size and weight.
        # The right loop is redrawn where it meets the enclosing stroke.
        sha=font['glyf']['shamlym']
        assert {(x-246,y) for x,y in joined.coordinates
                if sha.xMin<=x-246<=473 and sha.yMin<=y<=sha.yMax}=={
                (x,y) for x,y in sha.coordinates if x<=473}
        assert len(font.getGlyphOrder())==len(set(font.getGlyphOrder()))==font['maxp'].numGlyphs
        for tag in ('GSUB','GPOS'):
            assert {'brah','mlm2','DFLT'}<={r.ScriptTag for r in font[tag].table.ScriptList.ScriptRecord}
        for glyph in font.getGlyphOrder():
            if glyph.endswith('.br'):
                src=glyph.removesuffix('.br')
                assert font['hmtx'][src]==font['hmtx'][glyph]
                assert font['glyf'][src].getCoordinates(font['glyf'])[0]==font['glyf'][glyph].getCoordinates(font['glyf'])[0]
    font.flavor=None
    output=BytesIO()
    font.save(output)
    make_web=shape_function(output.getvalue())
    print(f'TTF and WOFF2 parsed. All {len(assigned)} assigned Brahmi characters covered.')
    assert [ord(c) for c in encode('കി')]==[0x11013,0x1103a]
    assert encode('കോ')==encode('കോ') and encode('കൌ')==encode('കൗ')
    assert encode('ന്\u200d')==encode('ൻ')
    try: encode('ൎ')
    except ValueError: pass
    else: raise AssertionError('Unmapped Malayalam character dropped')
    for b,m in EXAMPLES:
        assert encode(m)==b,(b,m)
        assert make_ml(m)==make_br(b)==make_web(b),(b,m)
    for b,m in {**TENS,**PRODUCTS}.items():
        assert make_ml(m)==make_br(b)==make_web(b),(b,m)
    print('Fixed examples and numerals passed.')
    shri_examples=['ശ്രീമതി','മഹാശ്രീ','ശ്രീശ്രീ','ശ്രീം','ശ്ര','ശ്രി','സ്രീ','ശ്ശ്രീ','ശ്\u200cരീ']
    for shape in (make_br,make_web):
        assert shape(SHRI)==shape('ശ്രീ')==make_ml('ശ്രീ')
        assert shape(JOINED)==LIGATURE
        assert shape(SHRI+JOINED)==make_ml('ശ്രീ')+LIGATURE
        assert shape(JOINED+encode('മതി'))==LIGATURE+make_ml('മതി')
        for other in ['ശ്രി','സ്രീ','ശ്ശ്രീ']:
            assert all(g[0]!='shriMlym' for g in shape(encode(other)+'\u200d'))
    simple=list(dict.fromkeys(WORDS+shri_examples+list(VOWELS+'എഒ൦൧൨൩൪൫൬൭൮൯൰൱൲')+list(CHILLU.values())+
                               [c+v for c in CONSONANTS for v in ENDINGS+['ഁ']]))
    for s in simple:
        b=encode(s)
        native=make_ml(s)
        assert native==make_br(s)==make_web(s),(s,'native Malayalam')
        assert native==make_br(b)==make_web(b),(s,b,native,make_br(b))
    print(f'HarfBuzz {hb.version_string()}, {len(simple):,} mixed examples passed for TTF and decoded WOFF2.')
    if apple:coretext(original,path,simple)
    if deep:
        for length in (1,2,3):
            n=0
            for cluster in product(CONSONANTS,repeat=length):
                stem=VIR.join(cluster)
                for suffix in ENDINGS:
                    s=stem+suffix
                    a=make_ml(s)
                    b=make_br(encode(s))
                    assert a==b,(s,a,b)
                    n+=1
            print(f'{length} consonant(s), {len(ENDINGS)} endings, all {n:,} TTF comparisons passed.')

        units=clusters(lambda s: tuple(item[0] for item in make_ml(s)))
        four=[s for s in units if len(s)==7]
        for stem in four:
            for suffix in ENDINGS:
                s=stem+suffix
                assert make_ml(s)==make_br(encode(s)),s
        print(f'{len(four):,} joined four-consonant forms, {len(ENDINGS)} endings, all {len(four)*len(ENDINGS):,} TTF comparisons passed.')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('directory',nargs='?',type=Path,default=HERE.parent/'fonts')
    ap.add_argument('--deep',action='store_true',help='Compare every 1-, 2- and 3-consonant group with 19 endings')
    ap.add_argument('--apple',action='store_true',help='Also use hb-shape with its Core Text backend on macOS')
    args=ap.parse_args()
    run(args.directory,args.deep,args.apple)
