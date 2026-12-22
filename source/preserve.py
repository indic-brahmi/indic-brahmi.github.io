"""Preserve unsupported inputs, both in the public mapping and in the font."""
from fontTools.ttLib import newTable
from fontTools.ttLib.tables import otTables as ot
from copy import deepcopy

# Explicit gaps for the earlier profiles, by Brahmi phonemic value.
# The two lla inputs share the same genuine lla. Short vowels require distinct
# forms. W is not used as a substitute for V when both are distinguished.
GAPS={
 'Gran':'short zh rr nn',
 # In Tamil, retain the conventional stop series (e.g. ka through gha).
 'Taml':'vocalic candra',
 'Telu':'nn',
 'Guru':'short vocalic ssa zh rr nn candra',
 'Beng':'short lla zh rr nn',
 'Tutg':'short nn',
 'Mtei':'short vocalic ii uu cha nya retro sha ssa lla zh rr nn candra',
 'Ahom':'short vocalic ca retro ya va sha ssa lla zh rr nn candra visarga',
 'Cakm':'short vocalic sha ssa lla zh rr nn',
 'Sylo':'short vocalic aa ii uu ai au nga nya nna ya va sha ssa lla zh rr nn candra visarga',
 'Lepc':'short-e vocalic ii ai au gha jha ddha nna dha bha ssa lla zh rr nn candra visarga',
 'Limb':'vocalic aa ii uu retro lla zh rr nn candra visarga',
 'Tibt':'short lla zh rr nn',
 'Saur':'zh rr nn',
 'Tirh':'short lla zh rr nn',
 'Knda':'nn',
 'Gujr':'short zh rr nn',
 'Orya':'short zh rr nn',
}
def strict(fam,tab):
    from profiles import FAMILIES,CONS,IV,DV,MOD
    sc=FAMILIES[fam][1]
    labels='ka kha ga gha nga ca cha ja jha nya tta ttha dda ddha nna ta tha da dha na pa pha ba bha ma ya ra la va sha ssa sa ha lla zh rr nn'.split()
    lookup={k:[c] for k,c in zip(labels,CONS[:-1],strict=True)}
    lookup['lla'].append(CONS[-1])
    lookup['retro']=CONS[10:15]
    lookup.update(candra=MOD[:1],anusvara=MOD[1:2],visarga=MOD[2:])
    for i,k in enumerate('a aa i ii u uu vr vrr vl vll e ai o au short-e short-o'.split()):
        lookup[k]=[IV[i],DV[i]]+([DV[0]] if i==1 else [])
    lookup['vocalic']=IV[6:10]+DV[6:10]
    lookup['short']=IV[14:]+DV[14:]
    gaps=GAPS.get(sc,'').split()
    if fam=='Bengali-Brahmi':gaps.append('va')
    for key in gaps:
        for c in lookup[key]:tab[c]=c
    if sc=='Wara':
        from profiles import B
        for i in range(9):tab[B(0x5b+i)]=chr(0x118ea+i)
    return tab

def layout(font):
    """Initialize layout lists only when the original face has none."""
    for tag in ('GSUB','GPOS','GDEF'):
        if tag in font:continue
        font[tag]=newTable(tag)
        table=font[tag].table=getattr(ot,tag)()
        table.Version=0x00010000
        if tag=='GDEF':
            table.GlyphClassDef=None
            table.AttachList=table.LigCaretList=table.MarkAttachClassDef=None
        else:
            for k,entry in [('Script','ScriptRecord'),('Feature','FeatureRecord'),('Lookup','Lookup')]:
                a=getattr(ot,k+'List')()
                setattr(table,k+'List',a)
                setattr(a,entry,[])
                setattr(a,k+'Count',0)
    g=font['GDEF'].table
    if not g.GlyphClassDef:
        g.GlyphClassDef=ot.ClassDef()
        g.GlyphClassDef.classDefs={}

def fallback_planner(br,shape_br,t,add,shape):
    """Copy Brahmi outlines into this face. Never depend on OS font fallback."""
    from profiles import CONS,IV,H,PULLI,DV,B,MOD
    cache={}
    glyphs=t['glyf']
    metrics=t['hmtx'].metrics
    def raw(n):
        if n not in cache:
            g=deepcopy(br['glyf'][n])
            assert not g.isComposite()
            g.removeHinting()
            cache[n]=add(g,*br['hmtx'][n],stem='orig')
        return cache[n]
    def plan(s):
        w,parts=shape_br(s)
        return w,tuple((raw(n),x,y) for n,x,y in parts)
    def bounds(item):
        n,x,y=item
        g=glyphs[n]
        if not g.numberOfContours:return None
        x+=metrics[n][1]-g.xMin
        return x+g.xMin,y+g.yMin,x+g.xMax,y+g.yMax
    def extend(p,c):
        # A dependent Brahmi mark with no analogue is centered above or
        # below its native host. The mark itself is copied without scaling.
        w,parts=p
        boxes=[b for b in map(bounds,parts) if b]
        left,low,right,high=min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes)
        n=raw(br.getBestCmap()[ord(c)])
        x1,y1,x2,y2=bounds((n,0,0))
        if c==MOD[2]:
            return w+metrics[n][0],parts+((n,w,0),)
        x=(left+right-x1-x2)//2
        if c in DV[4:10]:y=low-36-y2
        else:y=high+36-y1
        pad=max(0,25-x-x1)
        return max(w,x+x2+25)+pad,tuple((g,a+pad,b) for g,a,b in parts+((n,x,y),))
    def mixed(spelling,suffix):
        if not suffix:return shape(spelling)
        first=next((i for i,c in enumerate(suffix) if len(c)==1 and 0x11000<=ord(c)<0x11080),None)
        if first is None:return shape(spelling+''.join(suffix))
        p=shape(spelling+''.join(suffix[:first]))
        for c in suffix[first:]:
            p=extend(p,c)
        return p
    return plan,mixed

