"""Boundary features between independently shaped Brahmi syllables."""
from collections import defaultdict
from fontTools.ttLib.tables import otTables as ot
from fontTools.otlLib import builder as make

def bengali(t,order,classes,compose):
    # Native Bengali uses initial e/ai only at word starts. The pre-base
    # portions of the split vowels o/au follow the same convention.
    change={'evowelsigninibeng':'evowelsignbeng','aivowelsigninibeng':'aivowelsignbeng'}
    replacements={}
    gl=t['glyf']
    m=t['hmtx'].metrics
    for name in list(order):
        if not name.startswith('ib'):continue
        g=gl[name]
        if not g.isComposite() or g.components[0].glyphName not in change:continue
        shape=[]
        for c in g.components:
            n=change.get(c.glyphName,c.glyphName)
            shape.append((n,c.x+gl[n].xMin-m[n][1],c.y))
        replacements[name]=compose((m[name][0],tuple(shape)),'med')
    ids={n:i for i,n in enumerate(order)}
    st=ot.ChainContextSubst()
    st.Format=3
    st.BacktrackCoverage=[make.buildCoverage([n for n in order if n.startswith(('ib','in','cc','med')) and n in classes],ids)]
    st.BacktrackGlyphCount=1
    st.InputCoverage=[make.buildCoverage(list(replacements),ids)]
    st.InputGlyphCount=1
    st.LookAheadCoverage=[]
    st.LookAheadGlyphCount=0
    ll=t['GSUB'].table.LookupList
    rec=ot.SubstLookupRecord()
    rec.SequenceIndex=0
    rec.LookupListIndex=len(ll.Lookup)
    st.SubstCount=1
    st.SubstLookupRecord=[rec]
    ll.Lookup.append(make.buildLookup([make.buildSingleSubstSubtable(replacements)],table='GSUB',extension=True))
    ll.Lookup.append(make.buildLookup([st],table='GSUB',extension=True))
    ll.LookupCount=len(ll.Lookup)
    return ll.LookupCount-1

def pair_data(s):
    if s.Format==1:
        for a,group in zip(s.Coverage.glyphs,s.PairSet):
            for r in group.PairValueRecord:
                if r.Value1 and r.Value1.XAdvance:yield a,r.SecondGlyph,r.Value1.XAdvance
    elif s.Format==2:
        for a in s.Coverage.glyphs:
            left=s.ClassDef1.classDefs.get(a,0)
            row=s.Class1Record[left].Class2Record
            assert not getattr(row[0].Value1,'XAdvance',0)
            for b,right in s.ClassDef2.classDefs.items():
                value=getattr(row[right].Value1,'XAdvance',0)
                if value:yield a,b,value

def kern(t,family,added):
    lookups={'Tamil-Brahmi':[3,4],'Telugu-Brahmi':[26,27],
             'Grandhi-Brahmi':[81,83,84],'Nagari-Brahmi':[27]}.get(family,[])
    if family in ('Warang-Citi-Brahmi','Nag-Mundari-Brahmi','Tangsa-Brahmi','Wancho-Brahmi','Toto-Brahmi','Ol-Onal-Brahmi'):
        # A native pair may span the boundary between two Brahmi syllables.
        lookups=[i for i,r in enumerate(t['GPOS'].table.LookupList.Lookup) if r.LookupType==2]
    if not lookups:return []
    tab=t['GPOS'].table
    gdef=t['GDEF'].table
    classes=gdef.GlyphClassDef.classDefs
    attach=getattr(gdef.MarkAttachClassDef,'classDefs',{})
    ids=t.getReverseGlyphMap()
    glyf=t['glyf']
    result=[]
    for index in lookups:
        lk=tab.LookupList.Lookup[index]
        flag=lk.LookupFlag
        def visible(n):
            if classes.get(n)!=3:return True
            if flag & 8:return False
            return flag<256 or attach.get(n,0)==(flag>>8)
        left=defaultdict(list)
        right=defaultdict(list)
        for n in added:
            g=glyf[n]
            if not g.isComposite():continue
            edge=[c.glyphName for c in g.components if visible(c.glyphName)]
            if not edge:continue
            left[edge[-1]].append(n)
            # Internal base-to-tail kerning is already in the source plan.
            if not n.startswith('trail'):right[edge[0]].append(n)
        rows=defaultdict(dict)
        for raw in lk.SubTable:
            st=getattr(raw,'ExtSubTable',raw)
            for a,b,d in pair_data(st):
                if a in left and b in right:
                    # A specific pair takes precedence over a later class pair.
                    if family=='Wancho-Brahmi':rows[a].setdefault(b,d)
                    else:rows[a][b]=d
        if not rows:continue
        # Group native left/right edges by identical adjustments so the
        # matrix does not grow with the number of generated syllables.
        lhs=defaultdict(list)
        rhs=defaultdict(list)
        for a in rows:lhs[tuple(sorted(rows[a].items()))].extend(left[a])
        for b in sorted(set(b for row in rows.values() for b in row)):
            rhs[tuple((a,v[b]) for a,v in rows.items() if b in v)].append(b)
        bycol=[(bs[0],tuple(n for b in bs for n in right[b])) for bs in rhs.values()]
        pairs={}
        for keys,group in lhs.items():
            a=tuple(group)
            for name,d in keys:
                for rep,b in bycol:
                    if rep==name:
                        pairs[a,b]=(make.buildValue({'XAdvance':d}),None)
        if not pairs:continue
        pp=make.buildPairPosClassesSubtable(pairs,ids,4,0)
        ll=tab.LookupList
        result.append(len(ll.Lookup))
        ll.Lookup.append(make.buildLookup([pp],flags=flag & 8,table='GPOS',extension=True))
        ll.LookupCount=len(ll.Lookup)
    return result

# Cross-syllable kerning in these Noto versions can move a base and the
# following marks independently. Expose the trailing marks to GPOS so they
# travel with the start of the next syllable. The zero-width mark's origin
# is relative to the full advance of the syllable.
def split_marks(t,family,order,original_count,compose):
    index={'Tamil-Brahmi':3,'Telugu-Brahmi':26,'Grandhi-Brahmi':84}.get(family)
    if index is None:return []
    native=t['GPOS'].table.LookupList.Lookup[index]
    assert native.LookupFlag & 8
    kernable={a for sub in native.SubTable for a,b,d in pair_data(getattr(sub,'ExtSubTable',sub))}
    g=t['glyf']
    m=t['hmtx'].metrics
    classes=t['GDEF'].table.GlyphClassDef.classDefs
    # Already anchored marks travel with the base, independent of kerning.
    anchored={n for lk in t['GPOS'].table.LookupList.Lookup
              for st in lk.SubTable
              for n in getattr(getattr(getattr(st,'ExtSubTable',st),'MarkCoverage',None),'glyphs',())}
    parts={}
    tails={}
    for name in order[original_count:]:
        gl=g[name]
        if not gl.isComposite():continue
        cs=gl.components
        i=len(cs)
        while i>0 and classes.get(cs[i-1].glyphName)==3:i-=1
        if i==0 or i==len(cs) or cs[i-1].glyphName not in kernable:continue
        if all(c.glyphName in anchored for c in cs[i:]):continue
        advance=m[name][0]
        plan=tuple((c.glyphName,c.x+g[c.glyphName].xMin-m[c.glyphName][1]-advance,c.y) for c in cs[i:])
        if plan not in tails:
            tails[plan]=compose((0,plan),'trail')
            classes[tails[plan]]=3
        gl.components=cs[:i]
        m[name]=(advance,min(c.x+g[c.glyphName].xMin for c in cs[:i]))
        parts[name]=[name,tails[plan]]
    if not parts:return []
    ll=t['GSUB'].table.LookupList
    seq=list(parts.items())
    subs=[make.buildMultipleSubstSubtable(dict(seq[i:i+2800])) for i in range(0,len(seq),2800)]
    ll.Lookup.append(make.buildLookup(subs,table='GSUB',extension=True))
    ll.LookupCount=len(ll.Lookup)
    return [ll.LookupCount-1]
