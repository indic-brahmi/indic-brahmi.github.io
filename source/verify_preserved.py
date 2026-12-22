"""Audit preserved glyphs independently of the native script reference tests."""
from functools import lru_cache
from fontTools.ttLib import TTFont
from profiles import B,IV,DV,CONS,MOD,ASSIGNED,FAMILIES,H,PULLI,project,OUT,source
from verify import face
def inspect_font(tt):
    glyf=tt['glyf']
    @lru_cache(maxsize=2000)
    def shape(n):
        coords,ends,flags=glyf[n].getCoordinates(glyf)
        return (tuple(tuple(p) for p in coords),tuple(ends),tuple(b&1 for b in flags))
    @lru_cache(maxsize=5000)
    def parts(n):
        g=glyf[n]
        return tuple(a for sub in g.components for a in parts(sub.glyphName)) if g.isComposite() else (shape(n),)
    return shape,parts
source_t=TTFont(source('Brahmi'))
base_shape,base_parts=inspect_font(source_t)
base_cmap=source_t.getBestCmap()
br_run=face(source('Brahmi').read_bytes())
def audit(f):
    tab=project(f)
    path=OUT/(f+'.ttf')
    run=face(path.read_bytes())
    t=TTFont(path)
    web=TTFont(path.with_suffix('.woff2'))
    sig,parts=inspect_font(t)
    websig,_=inspect_font(web)
    tc=t.getBestCmap()
    if f=='Kodava-Brahmi':
        for font in [t,web]:
            assert not any(0xe000<=k<0xe100 for st in font['cmap'].tables for k in st.cmap)
    wc=web.getBestCmap()
    same=[c for c in ASSIGNED if tab[c]==c]
    for c in same:
        b=base_cmap[ord(c)]
        for ft,func,n in [(t,sig,tc[ord(c)]),(web,websig,wc[ord(c)])]:
            assert func(n)==base_shape(b),(f,c,'outline')
            assert ft['hmtx'][n]==source_t['hmtx'][b],(f,c,'metrics')
    if f=='Brahmi':return 0,0
    def plots(ft,runner,fn,seq):
        adv,xy=runner(seq)
        return adv,tuple(x for i,_,_ in xy for x in fn(ft.getGlyphName(i)))
    n=0
    for c in [c for c in CONS+IV if c in same]:
        for end in (['',H,PULLI]+DV+MOD+[v+m for v in DV for m in MOD] if c in CONS else ['']+MOD):
            seq=c+end
            a=plots(t,run,parts,seq)
            b=plots(source_t,br_run,base_parts,seq)
            assert a==b,(f,seq,a[0],b[0],len(a[1]),len(b[1]))
            n+=1
    # Also check native hosts with a Brahmi-only dependent mark.
    for c in [c for c in CONS if c not in same]:
        for v in [x for x in DV+MOD+[H,PULLI] if x in same]:
            vals=plots(t,run,parts,c+v)
            assert base_shape(base_cmap[ord(v)]) in vals[1],(f,c,v)
            n+=1
    # Distinct input letters may share the same mapped value only here.
    for group in [IV,CONS]:
        for c in group:
            equiv=[a for a in group if tab[a]==tab[c]]
            if len(equiv)==1 or equiv==[CONS[33],CONS[-1]]:continue
            assert f=='Tamil-Brahmi' and equiv in [CONS[:4],CONS[5:7],CONS[7:9],CONS[10:14],CONS[15:19],CONS[20:24]],(f,equiv)
    if f=='Tamil-Brahmi':assert [tab[c] for c in CONS[:4]]==list('கககக')
    assert project('Tigalari-Brahmi')[B(0x35)]==chr(0x113b5)
    assert project('Bengali-Brahmi')[B(0x2f)]==B(0x2f)
    assert project('Assamese-Brahmi')[B(0x2f)]=='ৱ'
    return len(same),n
if __name__=='__main__':
    import sys
    total,count=0,0
    for f in sys.argv[1:] or FAMILIES:
        same,n=audit(f)
        total+=same
        count+=n
        print(f'{f}: {same} preserved slots, {n} shaping checks.',flush=True)
    print(f'{total:,} preserved entries in both file formats. {count:,} shaping checks passed.')

