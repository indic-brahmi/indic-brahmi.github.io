"""Build a static OpenType font with Malayalam glyphs for Unicode Brahmi.
Run with Python 3.12 in this directory. No font installation or network is needed.
"""
from pathlib import Path
from itertools import product
from io import BytesIO
from copy import deepcopy
from hashlib import sha256
import csv
import unicodedata
import sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib import SVGPath
from fontTools.otlLib import builder as otb
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.otlLib.maxContextCalc import maxCtxFont
from symbols import install_symbols
from mapping import CONSONANTS, SIGNS, MAP, CHILLU, VIR, PULLI, encode, TENS, KEEP, PRODUCTS

HERE=Path(__file__).resolve().parent
ML=HERE/'upstream'/'NotoSerifMalayalam-VariableFont_wght.ttf'
BR=HERE/'upstream'/'NotoSansBrahmi-Regular.ttf'
OFL=HERE.parent/'OFL.txt'
STEM='Malayalam-Brahmi'
FAMILY='Malayalam-Brahmi'
VERSION='1.104'

def reference():
    assert sha256(ML.read_bytes()).hexdigest()=='d60a7caba4e8a462c05325b56d69f49d2050bd7b16408352ae847d48e251186a'
    t=TTFont(ML,recalcTimestamp=False)
    instantiateVariableFont(t,{'wght':400},inplace=True)
    del t['STAT']
    tmp=BytesIO()
    t.save(tmp)
    return tmp.getvalue()

def names(t):
    table=t['name']
    saved={i:table.getDebugName(i) for i in (0,9)}
    table.names=[]
    values={
        0:saved[0]+'\nCopyright 2022 The Noto Project Authors (https://github.com/notofonts/brahmi)', 1:FAMILY, 2:'Regular', 3:f'{VERSION};BRML;{STEM}',
        4:FAMILY,5:'Version '+VERSION,6:STEM,
        9:saved[9]+' (original outlines)',
        10:'An experimental Unicode Brahmi display font based on Noto Serif Malayalam 2.103. '
           'Adds Brahmi-to-Malayalam glyph mappings, conjuncts, vowel positioning and chillu rules. '
           'The stored characters remain unchanged.',
        13:OFL.read_text(encoding='utf8'),14:'https://openfontlicense.org/',
        16:FAMILY,17:'Regular'
    }
    for i,v in values.items():
        table.setName(v,i,3,1,0x409)
    t['head'].fontRevision=float(VERSION)
    t['head'].modified=3880569600  # fixed epoch for reproducible builds
    t['OS/2'].achVendID='BRML'
    t['OS/2'].usWeightClass=400

def attach(tag,tab,ids):
    lang=ot.LangSys()
    lang.LookupOrder=None
    lang.ReqFeatureIndex=0xFFFF
    lang.FeatureIndex=ids
    lang.FeatureCount=len(ids)
    rec=ot.ScriptRecord()
    rec.ScriptTag=tag
    rec.Script=ot.Script()
    rec.Script.DefaultLangSys=lang
    rec.Script.LangSysRecord=[]
    rec.Script.LangSysCount=0
    ls=tab.ScriptList
    assert not any(r.ScriptTag==tag for r in ls.ScriptRecord)
    ls.ScriptRecord.append(rec)
    ls.ScriptRecord.sort(key=lambda r:r.ScriptTag)
    ls.ScriptCount=len(ls.ScriptRecord)

def feature(tab,tag,indices):
    # Keep FeatureList alphabetic and preserve all existing LangSys indices.
    fl=tab.FeatureList
    index=sum(f.FeatureTag<=tag for f in fl.FeatureRecord)
    for sr in tab.ScriptList.ScriptRecord:
        for ls in [sr.Script.DefaultLangSys]+[r.LangSys for r in sr.Script.LangSysRecord]:
            if ls is None: continue
            ls.FeatureIndex=[i+(i>=index) for i in ls.FeatureIndex]
            if index<=ls.ReqFeatureIndex<0xFFFF: ls.ReqFeatureIndex+=1
    r=ot.FeatureRecord()
    r.FeatureTag=tag
    r.Feature=ot.Feature()
    r.Feature.FeatureParams=None
    r.Feature.LookupListIndex=indices
    r.Feature.LookupCount=len(indices)
    fl.FeatureRecord.insert(index,r)
    fl.FeatureCount=len(fl.FeatureRecord)
    return index

def clusters(shape):
    # Keep non-joining groups compositional. A visible virama separates two units.
    bases=list(CONSONANTS)
    for n in (2,3):
        for seq in product(CONSONANTS,repeat=n):
            s=VIR.join(seq)
            if 'viramamlym' not in shape(s):
                bases.append(s)
    for s in bases.copy():
        if len(s)==5:
            for c in 'യരവ':
                more=s+VIR+c
                if 'viramamlym' not in shape(more):
                    bases.append(more)
    return bases


def medial_rules(table,indices,g,unjoined,order):
    """Mark an internal virama if a medial ya/ra/va precedes a third consonant.

    A cluster such as C+virama+ya+virama+C normally leaves the first
    virama visible. Preserve legitimate ya/ra/va extensions and doubled
    ya/va. These contexts follow the default modern Noto 2.103 behavior.
    """
    ll=table.LookupList
    index=len(ll.Lookup)
    ll.Lookup.append(otb.buildLookup([otb.buildSingleSubstSubtable({g(VIR):unjoined})],table='GSUB'))
    cv={name:i for i,name in enumerate(order)}
    coverage=lambda s:otb.buildCoverage([g(c) for c in s],cv)
    exclude=lambda skip: ''.join(c for c in CONSONANTS if c not in skip)
    subs=[]
    def context(back,front):
        st=ot.ChainContextSubst()
        st.Format=3
        st.BacktrackCoverage=[coverage(s) for s in back[::-1]]
        st.BacktrackGlyphCount=len(back)
        st.InputCoverage=[coverage(VIR)]
        st.InputGlyphCount=1
        st.LookAheadCoverage=[coverage(s) for s in front]
        st.LookAheadGlyphCount=len(front)
        rec=ot.SubstLookupRecord()
        rec.SequenceIndex=0
        rec.LookupListIndex=index
        st.SubstLookupRecord=[rec]
        st.SubstCount=1
        subs.append(st)
    context([exclude('യ')],['യ',VIR,exclude('രവ')])
    context([exclude('വ')],['വ',VIR,exclude('യര')])
    context([exclude('യഴ')],['ര',VIR,exclude('യരവ')])
    context(['യഴ',VIR,'ര'],['ര'])
    indices.append(len(ll.Lookup))
    ll.Lookup.append(otb.buildLookup(subs,table="GSUB"))
    ll.LookupCount=len(ll.Lookup)

def build(out):
    out.mkdir(exist_ok=True,parents=True)
    original=reference()
    ref=hb.Font(hb.Face(original))
    t=TTFont(BytesIO(original),recalcTimestamp=False)
    order=t.getGlyphOrder().copy()
    base=t.getBestCmap().copy()
    g=lambda c:base[ord(c)]
    def shape(s):
        buf=hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        buf.language='und'
        hb.shape(ref,buf)
        return tuple(order[i.codepoint] for i in buf.glyph_infos)

    def add(name,src=None):
        if src:
            t['glyf'][name]=deepcopy(t['glyf'][src])
            t['hmtx'][name]=t['hmtx'][src]
        else:
            t['glyf'][name]=Glyph()
            t['hmtx'][name]=(0,0)
        order.append(name)
        return name

    # Keep the Malayalam cmaps and native OpenType scripts intact. Distinct input
    # glyphs allow a DFLT fallback without applying these rules to other scripts.
    slots={b:add('u%05X'%ord(b),g(m)) for b,m in MAP.items()}
    slots[PULLI]=add('u11070',g(VIR))
    # Keep the original Brahmi punctuation, two special breath signs and
    # the stand-alone numeral joiner where there is no direct Malayalam glyph.
    assert sha256(BR.read_bytes()).hexdigest()=='00ba4a7b3a0447be985b8476f59e9495881a200314928e2129fac3f4fd954bf6'
    br=TTFont(BR)
    assert t['head'].unitsPerEm==br['head'].unitsPerEm
    for b in sorted(KEEP):
        src=br.getBestCmap()[ord(b)]
        name=add('u%05X'%ord(b))
        slots[b]=name
        glyph=deepcopy(br['glyf'][src])
        assert not glyph.isComposite()
        glyph.removeHinting()
        t['glyf'][name]=glyph
        t['hmtx'][name]=br['hmtx'][src]
    for b,m in TENS.items():
        slots[b]=add('u%05X'%ord(b),g(m[0]))
    full={**base,**{ord(b):n for b,n in slots.items()}}
    for platform,enc in [(0,4),(3,10)]:
        st=CmapSubtable.newSubtable(12)
        st.platformID=platform
        st.platEncID=enc
        st.language=0
        st.cmap=full.copy()
        t['cmap'].tables.append(st)

    sub=t['GSUB'].table
    pos=t['GPOS'].table
    gdef=t['GDEF'].table.GlyphClassDef.classDefs
    indices=[]
    def lookup(method,items):
        if not items: return
        table=method(items)
        l=otb.buildLookup([table],table="GSUB")
        ll=sub.LookupList
        indices.append(len(ll.Lookup))
        ll.Lookup.append(l)
        ll.LookupCount=len(ll.Lookup)
    lig=otb.buildLigatureSubstSubtable
    multi=otb.buildMultipleSubstSubtable
    single=otb.buildSingleSubstSubtable
    # Spacing vowels must retain their advances in the Brahmi shaper. Give
    # those marks separate glyphs so Malayalam's original GDEF stays intact.
    spacing={}
    for name,k in list(gdef.items()):
        if k==3 and t['hmtx'][name][0]:
            alias=add(name+'.br',name)
            spacing[name]=alias
            gdef[alias]=1

    products={seq:add("num%02d"%i) for i,seq in enumerate(PRODUCTS)}
    lookup(lig,{tuple(slots[b] for b in seq):n for seq,n in products.items()})
    lookup(multi,{**{products[seq]:[g(c) for c in text] for seq,text in PRODUCTS.items()},
                  **{slots[b]:[g(c) for c in text] for b,text in TENS.items()}})
    lookup(single,{slots[b]:g(m) for b,m in MAP.items()})
    # Old Tamil pulli is non-joining. In this profile it requests a chillu.
    lookup(lig,{(g(c),slots[PULLI]):g(ch) for c,ch in CHILLU.items()})
    # Old-style explicit chillu requests are also accepted.
    lookup(lig,{(g(c),g(VIR),g('\u200d')):g(ch) for c,ch in CHILLU.items()})

    # Derive consonant units from the reference font's native shaping. Pack a
    # multi-glyph result only while the left part of a vowel is being moved.
    temps={}
    def pack(seq):
        if len(seq)==1:return seq[0]
        if seq not in temps:temps[seq]=add('bm%04d'%len(temps))
        return temps[seq]
    # Malayalam reorders a pre-base vowel over the whole unit when a
    # medial consonant is doubled, even if the resulting unit includes a
    # visible virama. Handle these long matches before marking any viramas.
    lookup(multi,{g("ൊ"):[g("െ"),g("ാ")],g("ോ"):[g("േ"),g("ാ")]})
    extended={}
    for first,medial in product(CONSONANTS,"യരവ"):
        text=VIR.join((first,medial,medial))
        seq=shape(text)
        if g(VIR) not in seq: continue
        for vowel in 'െേൈ':
            shaped=shape(text+vowel)
            extended[tuple(g(c) for c in text+vowel)]=pack(shaped)
    lookup(lig,extended)
    unjoined=add('explicitVirama',g(VIR))
    medial_rules(sub,indices,g,unjoined,order)
    bases=clusters(shape)
    units={s:shape(s) for s in bases}
    lookup(lig,{tuple(g(c) for c in s):pack(seq) for s,seq in units.items() if len(s)>1})
    lookup(single,{slots[PULLI]:g(VIR),unjoined:g(VIR)})
    left={}
    for s,seq in units.items():
        for vowel in 'െേൈ':
            pre=shape(s+vowel)
            assert pre==(g(vowel),)+seq
            left[pack(seq),g(vowel)]=pack(pre)
    lookup(lig,left)
    # A trailing ZWJ explicitly requests the handwritten form. Without it,
    # the packed śra and long ī use the ordinary forms from the base font.
    shri=add('shriMlym')
    pen=TTGlyphPen(None)
    # The artwork uses the font's own units. Its top aligns with ീ.
    svg=SVGPath(HERE/'malayalam-shri.svg',transform=(1,0,0,-1,0,843))
    svg.draw(Cu2QuPen(pen,max_err=0.75))
    glyph=pen.glyph(dropImpliedOnCurves=True)
    glyph.recalcBounds(t['glyf'])
    t['glyf'][shri]=glyph
    t['hmtx'][shri]=(glyph.xMax+glyph.xMin,glyph.xMin)
    gdef[shri]=2
    lookup(lig,{(pack(units['ശ്ര']),g('ീ'),g('\u200d')):shri})
    lookup(multi,{v:list(k) for k,v in temps.items()})

    # The remaining alternate vowels depend on the final visible component.
    # A second pack/unpack pass expresses two-to-two substitutions in OpenType.
    post={}
    old=set(temps)
    for s,seq in units.items():
        for vowel in SIGNS:
            if vowel in "െേൈൊോ":continue
            shaped=shape(s+vowel)
            if shaped==seq+(g(vowel),):continue
            n=len(seq)-1
            if shaped[:n]!=seq[:n]:
                n=0
            key=seq[n:]+(g(vowel),)
            value=pack(shaped[n:])
            assert post.get(key,value)==value
            post[key]=value
    lookup(lig,post)
    lookup(multi,{v:list(k) for k,v in temps.items() if k not in old})
    lookup(single,spacing)
    fi=feature(sub,'ccmp',indices)
    native=next(r.Script.DefaultLangSys.FeatureIndex for r in pos.ScriptList.ScriptRecord if r.ScriptTag=='mlm2')
    for tag in ['brah','DFLT']:
        attach(tag,sub,[fi])
        attach(tag,pos,native.copy())
    t.setGlyphOrder(order)
    t['maxp'].numGlyphs=len(order)
    install_symbols(t,FAMILY)
    names(t)
    os2=t['OS/2']
    os2.recalcUnicodeRanges(t)
    os2.usLastCharIndex=0xFFFF
    os2.usMaxContext=maxCtxFont(t)
    path=out/(STEM+'.ttf')
    t.save(path)
    t=TTFont(path,recalcTimestamp=False)
    t.flavor='woff2'
    t.save(out/(STEM+'.woff2'))
    print('Brahmi slots',len(slots),'joined bases',len(units)-len(CONSONANTS),
          'pre-vowel rules',len(left),'post-vowel rules',len(post),
          'TTF size',path.stat().st_size)
    with (out/'Malayalam-Brahmi.tsv').open('w',encoding='utf8',newline='') as file:
        w=csv.writer(file,delimiter='\t',lineterminator='\n')
        w.writerow(['Input','Brahmi code points','Name or role','Malayalam display','Display code points'])
        fmt=lambda s:' '.join(f'U+{ord(c):04X}' for c in s)
        for b,m in sorted({**MAP,PULLI:VIR,**TENS,**{x:x for x in KEEP}}.items()):
            w.writerow([b,fmt(b),unicodedata.name(b),m,fmt(m)])
        for seq,m in PRODUCTS.items():
            w.writerow([seq,fmt(seq),'Multiplicative numeral',m,fmt(m)])
        for c,m in CHILLU.items():
            b=encode(m)
            w.writerow([b,fmt(b),'Chillu convention',m,fmt(m)])
    return path

if __name__=='__main__':
    build(Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/'fonts')
