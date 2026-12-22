"""Generate independent OpenType fonts over the Unicode Brahmi block."""
import argparse
import csv
import json
from hashlib import sha256
from copy import deepcopy
from io import BytesIO
from collections import defaultdict
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
from fontTools.otlLib import builder as otb
from fontTools.otlLib.maxContextCalc import maxCtxFont
import uharfbuzz as hb
from malayalam import attach, feature
from symbols import install_symbols
import spacing,regional,nextfonts,preserve
from profiles import (B,FAMILIES,CONS,IV,DV,MOD,H,PULLI,ASSIGNED,EXTENDED,source,encode,
                      project,ROOT,OUT,HERE,UP,product,ud)

def identify(t,family):
    names=t['name']
    original=names.getDebugName(1)
    info=names.getDebugName(0) or (HERE/'OFL-Mallige.txt').read_text().splitlines()[0]
    designer=names.getDebugName(9) or 'Noto Project Authors'
    if family!='Brahmi':info+='\nCopyright 2022 The Noto Project Authors (https://github.com/notofonts/brahmi)'
    if family=='Tigalari-Brahmi':designer='Prahlad Prasad Tantry'
    names.names=[]
    data={0:info,1:family,2:'Regular',3:'1.101;INBR;'+family,4:family,5:'Version 1.101',
          6:family,9:designer+' (original outlines)',10:'Indic Brahmi. A Unicode Brahmi display font derived from '+original+'.',
          13:(ROOT/'OFL.txt').read_text(encoding='utf8'),14:'https://openfontlicense.org/',16:family,17:'Regular'}
    for i,s in data.items():names.setName(s,i,3,1,0x409)
    t['head'].modified=3880569600
    t['head'].fontRevision=1.101
    t['OS/2'].achVendID='INBR'
    t['OS/2'].usLastCharIndex=65535
    t['OS/2'].recalcUnicodeRanges(t)
    t['OS/2'].usMaxContext=maxCtxFont(t)

def save(t,family):
    OUT.mkdir(exist_ok=True)
    install_symbols(t,family)
    identify(t,family)
    dest=OUT/(family+'.ttf')
    t.save(dest)
    w=TTFont(dest,recalcTimestamp=False)
    w.flavor='woff2'
    w.save(dest.with_suffix('.woff2'))
    return dest.stat().st_size

def load_ref(family):
    blob=source(family).read_bytes()
    f=TTFont(BytesIO(blob),recalcTimestamp=False)
    engine=hb.Font(hb.Face(blob))
    order=f.getGlyphOrder().copy()
    def shape(text):
        buf=hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        buf.language=FAMILIES[family][2]
        hb.shape(engine,buf)
        x=0
        components=[]
        for info,pt in zip(buf.glyph_infos,buf.glyph_positions,strict=True):
            assert info.codepoint,(family,text,[hex(ord(c))for c in text])
            components.append((order[info.codepoint],x+pt.x_offset,pt.y_offset))
            x+=pt.x_advance
        return (x,tuple(components))
    return f,shape

def install_cmap(t,entries):
    full={**t.getBestCmap(),**entries}
    cm=t['cmap']
    cm.tables=[s for s in cm.tables if s.format!=12]
    for platform,enc in [(0,4),(3,10)]:
        st=CmapSubtable.newSubtable(12)
        st.platformID=platform
        st.platEncID=enc
        st.language=0
        st.cmap=full.copy()
        cm.tables.append(st)

def build(family):
    if family=='Malayalam-Brahmi':
        from malayalam import build as make
        make(OUT)
        return
    t,shape=load_ref(family)
    if family=='Brahmi':
        print(family,save(t,family),flush=True)
        return
    table=project(family)
    sc=FAMILIES[family][1]
    preserve.layout(t)
    linear=sc in nextfonts.LINEAR
    explicit=sc in nextfonts.EXPLICIT
    base=t.getBestCmap()
    glyphs=t['glyf']
    m=t['hmtx'].metrics
    order=t.getGlyphOrder().copy()
    original_count=len(order)
    classes=t['GDEF'].table.GlyphClassDef.classDefs
    # New glyphs are separate from the native cmap. In particular, a dependent
    # vowel may have a positive advance even when Brahmi classifies it as Mn.
    def add(gl,width,bearing,stem='ib'):
        name=stem+str(len(order))
        order.append(name)
        glyphs.glyphs[name]=gl
        m[name]=(width,bearing)
        classes[name]=1
        return name
    def compose(plan,stem='ib'):
        width,pieces=plan
        g=Glyph()
        g.numberOfContours=-1
        g.components=[]
        left=None
        for name,x,y in pieces:
            raw=glyphs[name]
            if not raw.numberOfContours:continue
            # The source font and the new composite must share the same origin.
            off=x+m[name][1]-raw.xMin
            comp=GlyphComponent()
            comp.glyphName=name
            comp.x,comp.y=off,y
            comp.flags=0
            g.components.append(comp)
            edge=off+raw.xMin
            left=edge if left is None else min(edge,left)
        if not g.components:return add(Glyph(),width,0,stem)
        return add(g,width,left,stem)
    br,shape_br=load_ref('Brahmi')
    brahmi_plan,mixed=preserve.fallback_planner(br,shape_br,t,add,shape)
    assert br['head'].unitsPerEm==t['head'].unitsPerEm==1000
    # Native Brahmi signs that have no counterpart retain their original form.
    def slot(b,text):
        if not text or text==b:
            src=br.getBestCmap()[ord(b)]
            gl=deepcopy(br['glyf'][src])
            assert not gl.isComposite()
            gl.removeHinting()
            return add(gl,*br['hmtx'][src],stem='br')
        if explicit and b in CONS:return compose(shape(text+table[IV[0]]),'in')
        if linear and len(text)>1:return compose(shape(text),'in')
        if sc in ('Tutg','Tirh','Tibt') and (b in IV or b in CONS):return compose(shape(text),'in')
        if len(text)==1:
            name=base[ord(text)]
            return compose((m[name][0],((name,0,0),)),'in')
        if b in DV:return compose(shape(text[-1]) if ud.category(text[-1])[0]!='M' else
                                  (m[base[ord(text[-1])]][0],((base[ord(text[-1])],0,0),)),'in')
        return compose(shape(text),'in')
    inputs={}
    rep={}
    for b in ASSIGNED:
        value=table[b]
        # Share equal spellings within a single role, never across roles.
        key=(('c' if b in CONS else 'v' if b in DV else 'a' if b in IV else 'm' if b in MOD else b),value)
        if b in DV+MOD:key=(b,value)
        if key not in rep:rep[key]=slot(b,value)
        inputs[b]=rep[key]
    install_cmap(t,{ord(b):n for b,n in inputs.items()})
    def unique(keys):
        seen=set()
        for k in keys:
            if inputs[k] not in seen:
                yield k
                seen.add(inputs[k])
    cons=[b for b in unique(CONS) if table[b]!=b]
    marks=list(unique(MOD))
    vowels=list(unique(DV))
    ligs={}
    roots={inputs[k]:table[k] for k in cons}
    groups=[] if linear else list(product(cons,repeat=2))+[encode(s).split(H) for s in EXTENDED]
    for seq in groups:
        if any(table[x]==x for x in seq):continue
        assert all(k in CONS for k in seq),seq
        key=tuple(inputs[k] for k in H.join(seq))
        if key in ligs:continue
        spelling=regional.join(sc,[table[k] for k in seq],table[H])
        if spelling is None:continue
        name=compose(shape(spelling),'cc')
        roots[name]=spelling
        ligs[key]=name

    # A second stage resolves vowel placement over the entire consonant group.
    # Keep the original outlines as composite components. Their positions come
    # from the target font's own Indic shaper, in design units, at build time.
    outputs={}
    ending_rules={}
    def resolve(target):
        plan=target if isinstance(target,tuple) else shape(target)
        if plan not in outputs:outputs[plan]=compose(plan)
        return outputs[plan]
    def ending(host,*ends):
        suffix=[table[c] for c in ends]
        if len(ends)>1 and suffix[0]==ends[0]:suffix[1:]=list(ends[1:])
        return resolve(mixed(host,suffix))
    for first,spelling in roots.items():
        for suffix in vowels+marks+[H,PULLI]:
            key=(first,inputs[suffix])
            if suffix in (H,PULLI) and table[suffix]!=suffix:
                target=regional.terminal(sc,spelling,table[suffix])
                if target:ending_rules[key]=resolve(target)
            else:
                host=spelling+(table[IV[0]] if explicit and suffix in MOD else '')
                ending_rules[key]=ending(host,suffix)
        for v in vowels:
            # A combined nasal mark can sit over the vowel, not the consonant.
            for end in (marks if first.startswith('in') else [B(1)]):
                key=(first,inputs[v],inputs[end])
                ending_rules[key]=ending(spelling,v,end)
            # Tulu uses A / AA with virama for ŭ / ŭ̄ (Unicode 17, Figure 15-7).
            if sc=='Tutg' and v in DV[:2]:
                ending_rules[first,inputs[v],inputs[H]]=resolve(spelling+table[v]+table[H])
    # Keep an unsupported base together with its own Brahmi marks.
    # This prevents dangling native combining signs or a stranded virama.
    for b in CONS+IV:
        if table[b]!=b:continue
        for end in (DV+MOD+[H,PULLI] if b in CONS else MOD):
            ending_rules[inputs[b],inputs[end]]=resolve(brahmi_plan(b+end))
        if b in CONS:
            for v in DV:
                for end in MOD:
                    ending_rules[inputs[b],inputs[v],inputs[end]]=resolve(brahmi_plan(b+v+end))
    for iv in unique(IV):
        if table[iv]==iv:continue
        if sc=='Tutg' and iv in IV[:2]:
            ending_rules[inputs[iv],inputs[H]]=resolve(table[iv]+table[H])
        for end in marks:ending_rules[inputs[iv],inputs[end]]=ending(table[iv],end)
    assert len(order)<65535,(family,len(order))
    # Limit individual subtables so all internal offsets fit in 16 bits.
    # Never split the rules for a first glyph between subtables.
    sub=t['GSUB'].table
    if sc=='Qaaa':
        # The draft's PUA keys are only an internal drawing index.
        for cm in t['cmap'].tables:
            for cp in list(cm.cmap):
                if 0xe000<=cp<0xe100:del cm.cmap[cp]
    if sc=='Tibt':
        # The upstream Tibetan GSUB contains over 1100 lookups. Give the
        # subtables long offsets before appending the new Brahmi rules.
        for i,l in enumerate(sub.LookupList.Lookup):
            if l.LookupType!=7:
                sub.LookupList.Lookup[i]=otb.buildLookup(list(l.SubTable),flags=l.LookupFlag,
                  markFilterSet=getattr(l,'MarkFilteringSet',None),table='GSUB',extension=True)
    ids=[]
    for records in (ligs,ending_rules):
        if not records:continue
        perFirst=defaultdict(dict)
        for key,val in records.items():perFirst[key[0]][key]=val
        chunks=[]
        chunk={}
        for group in perFirst.values():
            if len(chunk)+len(group)>1800:
                chunks.append(otb.buildLigatureSubstSubtable(chunk))
                chunk={}
            chunk.update(group)
        if chunk:chunks.append(otb.buildLigatureSubstSubtable(chunk))
        ll=sub.LookupList
        ids.append(len(ll.Lookup))
        ll.Lookup.append(otb.buildLookup(chunks,table='GSUB',extension=True))
        ll.LookupCount=len(ll.Lookup)
    late=spacing.split_marks(t,family,order,original_count,compose)
    if sc=='Tutg':
        # Some USE versions break a syllable before a final killer following
        # a vowel. A required ligature runs after that syllable boundary.
        later={}
        for iv in IV[:2]:
            later[inputs[iv],inputs[H]]=ending_rules[inputs[iv],inputs[H]]
        for first in roots:
            for v in DV[:2]:
                a=ending_rules[first,inputs[v]]
                pair=a,inputs[H]
                final=ending_rules[first,inputs[v],inputs[H]]
                assert later.get(pair,final)==final
                later[pair]=final
        ll=sub.LookupList
        kv=list(later.items())
        subs=[otb.buildLigatureSubstSubtable(dict(kv[i:i+1400])) for i in range(0,len(kv),1400)]
        late.append(len(ll.Lookup))
        ll.Lookup.append(otb.buildLookup(subs,table='GSUB',extension=True))
        ll.LookupCount=len(ll.Lookup)
    if FAMILIES[family][1]=='Beng':
        late.append(spacing.bengali(t,order,classes,compose))
    assert len(order)<65535,(family,len(order))
    # Keep syllables with similar edges together in the kerning classes.
    def edges(n):
        g=glyphs[n]
        if not g.isComposite():return ('','','','')
        ns=[c.glyphName for c in g.components]
        main=[c for c in ns if classes.get(c)!=3] or ns
        return (main[-1],ns[-1],main[0],ns[0])
    if FAMILIES[family][1] in ('Taml','Telu','Gran','Deva'):
        order[original_count:]=sorted(order[original_count:],key=edges)
    t.setGlyphOrder(order)
    t['maxp'].numGlyphs=len(order)
    t.getReverseGlyphMap(rebuild=True)
    k=spacing.kern(t,family,order[original_count:])
    positions=[feature(t['GPOS'].table,'kern',k)] if k else []
    features=[feature(sub,'ccmp',ids)]
    if late:features.append(feature(sub,'rlig',late))
    # Preserve native scripts. The Brahmi run has its own layout and metrics.
    for tab,idx in [(sub,features),(t['GPOS'].table,positions)]:
        attach('brah',tab,idx)
        if not any(r.ScriptTag=='DFLT' for r in tab.ScriptList.ScriptRecord):
            attach('DFLT',tab,idx)
        elif tab is sub:
            lang=next(r.Script.DefaultLangSys for r in tab.ScriptList.ScriptRecord if r.ScriptTag=='DFLT')
            if lang:
                lang.FeatureIndex=sorted(set(lang.FeatureIndex+features))
                lang.FeatureCount=len(lang.FeatureIndex)
    t.setGlyphOrder(order)
    t['maxp'].numGlyphs=len(order)
    t['post'].formatType=3.0
    print(family,len(order),'glyphs',len(ligs),'clusters',len(ending_rules),'endings',flush=True)
    size=save(t,family)
    print(family,size,'bytes',flush=True)

def tables():
    out=ROOT/'mapping.tsv'
    with out.open('w',encoding='utf8',newline='') as stream:
        w=csv.writer(stream,delimiter='\t',lineterminator='\n')
        w.writerow(['Code point','Unicode name',*FAMILIES])
        maps=[project(f) for f in FAMILIES]
        for c in ASSIGNED:
            def label(i,f):
                dest=maps[i][c]
                if FAMILIES[f][1]=='Qaaa' and dest!=c:return 'Kodava '+ud.name(c).removeprefix('BRAHMI ')
                return dest if dest else '[suppress inherent a]'
            w.writerow([f'U+{ord(c):05X}',ud.name(c),*(label(i,f) for i,f in enumerate(FAMILIES))])
    with (ROOT/'preserved.tsv').open('w',encoding='utf8',newline='') as stream:
        w=csv.writer(stream,delimiter='\t',lineterminator='\n')
        w.writerow(['Family','Brahmi input','Character','Unicode name'])
        for f,m in zip(FAMILIES,maps):
            if f=='Brahmi':continue
            for c in ASSIGNED:
                if m[c]==c:w.writerow([f,f'U+{ord(c):05X}',c,ud.name(c)])
    (ROOT/'families.json').write_text(json.dumps({f:{'script':s,'display_code':c,'language':l,
          'stored_script':'Brah','source':source(f).name,'desktop':'fonts/'+f+'.ttf','web':'fonts/'+f+'.woff2'}
            for f,(s,c,l) in FAMILIES.items()},ensure_ascii=False,indent=2)+'\n')
def check_sources():
    for line in (HERE/'checkpoints.txt').read_text().splitlines():
        digest,filename=line.split('  ')
        assert sha256((UP/filename).read_bytes()).hexdigest()==digest,filename
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('family',nargs='*',help='By default, build all families')
    args=parser.parse_args()
    check_sources()
    if not args.family:tables()
    for f in args.family or FAMILIES:
        if f not in FAMILIES:parser.error('Unknown family '+f)
        build(f)
