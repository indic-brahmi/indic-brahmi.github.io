"""Cross-check generated fonts using native HarfBuzz shaping and macOS Core Text."""
import sys,io,json,subprocess,hashlib
import argparse
from itertools import product
from functools import lru_cache
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from profiles import (OUT,source,FAMILIES,project,CONS,MOD,IV,DV,ASSIGNED,EXTENDED,B,H,
                      SAMPLES,encode,render_as_text,PULLI)
from families import check_sources
from symbols import OM_FORMS, SVASTI
import regional

def face(data,language='und'):
    ft=hb.Font(hb.Face(data))
    def run(s):
        b=hb.Buffer()
        b.add_str(s)
        b.guess_segment_properties()
        b.language=language
        hb.shape(ft,b)
        x=0
        pieces=[]
        for i,p in zip(b.glyph_infos,b.glyph_positions,strict=True):
            assert i.codepoint!=0,(s,language)
            pieces.append((i.codepoint,x+p.x_offset,p.y_offset))
            x+=p.x_advance
        return x,tuple(pieces)
    return run

def cases(deep):
    for c in IV:
        for s in ['']+MOD:yield c+s
    suffixes=['',H,PULLI]+DV+MOD+[v+B(1) for v in DV]
    for c in CONS:
        for s in suffixes+[v+m for v in DV for m in (B(0),B(2))]:yield c+s
    if deep:
        for a,b in product(CONS,repeat=2):
            for s in suffixes:yield a+H+b+s
        for s in sorted(set(EXTENDED)):
            for end in suffixes:yield encode(s)+end


def run(fam,deep,apple):
    path=OUT/(fam+'.ttf')
    data=path.read_bytes()
    tt=TTFont(io.BytesIO(data),recalcTimestamp=False,checkChecksums=2)
    web=TTFont(path.with_suffix('.woff2'),recalcTimestamp=False)
    native_sign=OM_FORMS.get(fam,SVASTI)
    donor=TTFont(source(fam if fam in OM_FORMS else 'Tibetan-Brahmi'))
    original_sign=donor.getBestCmap()[ord(native_sign)]
    for ft in (tt,web):
        assert ft['name'].getDebugName(1)==ft['name'].getDebugName(6)==fam
        assert 'OPEN FONT LICENSE' in ft['name'].getDebugName(13)
        assert all(ord(c) in ft.getBestCmap() for c in ASSIGNED)
        sign=ft.getBestCmap()[ord(SVASTI)]
        if fam in OM_FORMS:
            assert sign==ft.getBestCmap()[ord(native_sign)],fam
        assert ft['hmtx'][sign]==donor['hmtx'][original_sign],fam
        assert ft['glyf'][sign].getCoordinates(ft['glyf'])[0]==donor['glyf'][original_sign].getCoordinates(donor['glyf'])[0],fam
        assert len(ft.getGlyphOrder())==len(set(ft.getGlyphOrder()))==ft['maxp'].numGlyphs
        assert 'brah' in [s.ScriptTag for s in ft['GSUB'].table.ScriptList.ScriptRecord]
    web.flavor=None
    blob=io.BytesIO()
    web.save(blob)
    web_run=face(blob.getvalue())
    out_run=face(data)
    # HarfBuzz decomposes Tibetan U+0F00 during shaping. The alias uses
    # the precomposed glyph checked against the original outline above.
    assert out_run(SVASTI)==web_run(SVASTI),fam
    if fam!='Tibetan-Brahmi':assert out_run(SVASTI)==out_run(native_sign),fam
    samples=list(dict.fromkeys([encode(s) for s in SAMPLES+['തുളു','ക','കി','കു','കൈ','കോ','കൊ','ക്ഷേത്ര','ഭാരത','ക്ക','ഗ്ര','ക്ര','ക്ല','പൂ','മന','ലോക','മാല','കൃ','ശക്തി','വിദ്യ','റ','ഴ','ആ','വർ','മരം','പേര്','സീത']]))
    if fam=='Tigalari-Brahmi':samples.extend([encode('ക')+H,encode('കാ')+H])
    for s in samples:assert out_run(s)==web_run(s),(fam,s,'web')
    if apple:
        args=['hb-shape','--no-glyph-names','--shapers=coretext','--output-format=json',str(path)]
        r=subprocess.run(args,input='\n'.join(samples)+'\n',text=True,capture_output=True,check=True)
        for s,row in zip(samples,r.stdout.splitlines(),strict=True):
            apple_data=json.loads(row)
            adv,parts=out_run(s)
            assert [int(v['g']) for v in apple_data]==[p[0] for p in parts],(fam,s,apple_data,parts)
            assert abs(sum(k['ax'] for k in apple_data)-adv)<=1,(fam,s,adv,apple_data)
    if fam in ('Brahmi','Malayalam-Brahmi'):
        if fam=='Brahmi':
            original=face(source(fam).read_bytes())
            for s in samples:assert original(s)==out_run(s),(fam,s)
        print(f'{fam}: 115 code points, {len(samples)} TTF/WOFF2 samples'+(' and Core Text' if apple else '')+'.',flush=True)
        return
    # Strip the one layer of positioning composites, then compare the original
    # component IDs and their design-space origins, not rasterized pixels.
    table=project(fam)
    native=face(source(fam).read_bytes(),FAMILIES[fam][2])
    og=TTFont(source(fam))
    original_count=og['maxp'].numGlyphs
    # Empty marks and positioning placeholders carry no outlines. Keep their
    # effects on all later origins and advances, but skip the empty shapes.
    invisible={i for i,n in enumerate(og.getGlyphOrder()) if not og['glyf'][n].numberOfContours}
    glyf=tt['glyf']
    order=tt.getGlyphOrder()
    @lru_cache(maxsize=None)
    def single(i):
        g=glyf[order[i]]
        if i<original_count:return ((i,0,0),)
        if g.numberOfContours==0:return ()
        assert g.isComposite(), (fam,i,order[i])
        result=[]
        for comp in g.components:
            nm=comp.glyphName
            idx=tt.getGlyphID(nm)
            assert idx<original_count,(i,nm)
            x=comp.x+glyf[nm].xMin-tt['hmtx'][nm][1]
            result.append((idx,x,comp.y))
        return tuple(result)
    n=0
    bad=0
    import itertools
    extended=['തുളു','കി','ലിപി','രവി','ഭാരത','ക്ഷേത്ര',*SAMPLES] if fam not in regional.EXTRA else ['കി','ലിപി']
    extra=[]
    if fam=='Tigalari-Brahmi':
        extended+=['തുളു']
        assert ''.join(table[c] for c in encode('തുളു'))=='𑎡𑎻𑎳𑎻'
        extra=[x+H for x in IV[:2]+[c+v for c in CONS for v in DV[:2]]]
    # Mixed-script cases are independently checked by verify_preserved.py.
    import nextfonts
    sc=FAMILIES[fam][1]
    for seq in itertools.chain(cases(deep),map(encode,extended),extra):
        if any(table[c]==c for c in seq):continue
        dst=(''.join(table[c] for c in seq) if fam not in regional.EXTRA or seq in (encode('തുളു'),encode('ലിപി')) else
             regional.reference(FAMILIES[fam][1],seq,table))
        if sc in nextfonts.LINEAR:dst=nextfonts.spell(sc,seq,table)
        if dst is None:continue
        adv,pieces=out_run(seq)
        observed=(adv,tuple((j,x+dx,y+dy)for i,x,y in pieces for j,dx,dy in single(i)))
        width,src=native(dst)
        expected=(width,tuple(x for x in src if x[0] not in invisible))
        if observed!=expected:
            if bad<4:print('Mismatch',fam,seq,dst,observed,expected,flush=True)
            bad+=1
        n+=1
    print(f'{fam}: 115 code points, {len(samples)} TTF/WOFF2 samples'+(' and Core Text' if apple else '')+f'. Native comparisons {n:,}, differences {bad:,}.',flush=True)
    assert not bad,fam

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names',nargs='*')
    parser.add_argument('--apple',action='store_true')
    parser.add_argument('--deep',action='store_true')
    args=parser.parse_args()
    check_sources()
    assert project('Bengali-Brahmi')[B(0x2d)]=='র'
    assert project('Assamese-Brahmi')[B(0x2d)]=='ৰ'
    assert project('Assamese-Brahmi')[B(0x2f)]=='ৱ'
    assert encode('കി')==B(0x13)+B(0x3a)
    for f in args.names or FAMILIES:
        run(f,args.deep,args.apple)
