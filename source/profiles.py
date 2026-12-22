"""Shared Brahmi input conventions and target orthographies."""
from pathlib import Path
from itertools import product
import unicodedata as ud
from mapping import MAP, KEEP, TENS, PULLI, encode, VIR

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
UP=HERE/'upstream'
OUT=ROOT/'fonts'
FAMILIES={
    'Brahmi':('Brahmi','Brah','und'),
    'Malayalam-Brahmi':('Malayalam','Mlym','ml'),
    'Grandhi-Brahmi':('Grantha','Gran','sa'),
    'Tamil-Brahmi':('Tamil','Taml','ta'),
    'Telugu-Brahmi':('Telugu','Telu','te'),
    'Nagari-Brahmi':('Devanagari','Deva','hi'),
    'Gurumukhi-Brahmi':('Gurmukhi','Guru','pa'),
    'Bengali-Brahmi':('Bengali','Beng','bn'),
    'Assamese-Brahmi':('Bengali','Beng','as'),
}
from regional import EXTRA,upstream,make_table
FAMILIES.update(EXTRA)
def source(fam):
    if fam in EXTRA:return UP/upstream(fam)
    face=FAMILIES[fam][0]
    return UP/('NotoSerifMalayalam-VariableFont_wght.ttf' if face=='Malayalam' else f'NotoSans{face}-Regular.ttf')
B=lambda n:chr(0x11000+n)
CONS=[B(k) for k in range(0x13,0x38)]+[B(0x75)]
IV=[B(k) for k in range(5,0x13)]+[B(0x71),B(0x72)]
DV=[B(k) for k in range(0x38,0x46)]+[B(0x73),B(0x74)]
MOD=[B(k) for k in (0,1,2)]
H=B(0x46)
ASSIGNED=[B(i) for i in range(128) if ud.name(B(i),'').startswith('BRAHMI ')]
assert len(ASSIGNED)==115
# Parallel entries follow the Brahmi order. The final vowel signs are the two
# short vowels. The final four consonants are Old Tamil LLLA, RRA, NNNA, LLA.
DATA={
'Deva':('अआइईउऊऋॠऌॡएऐओऔऎऒ','ाािीुूृॄॢॣेैोौॆॊ',
        'कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळऴऱऩळ','ँंः','्','०'),
'Telu':('అఆఇఈఉఊఋౠఌౡఏఐఓఔఎఒ','ాాిీుూృౄౢౣేైోౌెొ',
        'కఖగఘఙచఛజఝఞటఠడఢణతథదధనపఫబభమయరలవశషసహళఴఱనళ','ఁంః','్','౦'),
'Taml':('அ ஆ இ ஈ உ ஊ ரு ரூ லு லூ ஏ ஐ ஓ ஔ எ ஒ'.split(),
        'ா ா ி ீ ு ூ ்ரு ்ரூ ்லு ்லூ ே ை ோ ௌ ெ ொ'.split(),
        'ககககஙசசஜஜஞடடடடணததததநபபபபமயரலவஶஷஸஹளழறனள','ஂஂஃ','்','௦'),
'Guru':('ਅ ਆ ਇ ਈ ਉ ਊ ਰਿ ਰੀ ਲਿ ਲੀ ਏ ਐ ਓ ਔ ਏ ਓ'.split(),
        'ਾ ਾ ਿ ੀ ੁ ੂ ੍ਰਿ ੍ਰੀ ੍ਲਿ ੍ਲੀ ੇ ੈ ੋ ੌ ੇ ੋ'.split(),
        'ਕਖਗਘਙਚਛਜਝਞਟਠਡਢਣਤਥਦਧਨਪਫਬਭਮਯਰਲਵਸ਼ਸ਼ਸਹਲ਼ਲ਼ੜਨਲ਼','ਁਂਃ','੍','੦'),
'Beng':('অআইঈউঊঋৠঌৡএঐওঔএও','াািীুূৃৄৢৣেৈোৌেো',
        'কখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলবশষসহললরনল','ঁংঃ','্','০'),
}
def grantha(chars):
    return ''.join(chr(0x11300+ord(c)-0x900) for c in chars)
DATA['Gran']=(grantha('अआइईउऊऋॠऌॡएऐओऔएओ'),grantha('ाािीुूृॄॢॣेैोौेो'),
              grantha('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळळरनळ'),grantha('ँंः'),grantha('्'),'௦')
def project(fam):
    from preserve import strict
    return strict(fam,candidates(fam))

def candidates(fam):
    script,code,lang=FAMILIES[fam]
    if fam in EXTRA:return make_table(code)
    if code=='Brah':return {b:b for b in ASSIGNED}
    if code=='Mlym':return {**MAP,**TENS,PULLI:VIR,**{b:b for b in KEEP}}
    iv,dv,cons,mods,vir,zero=DATA[code]
    if lang=='as':
        cons=cons.replace('র','ৰ')
        cons=cons[:0x2f-0x13]+'ৱ'+cons[0x30-0x13:]
    table={**dict(zip(IV,iv,strict=True)),**dict(zip(DV,dv,strict=True)),
            **dict(zip(CONS,cons,strict=True)),**dict(zip(MOD,mods,strict=True)),
            H:vir,PULLI:vir,B(0x47):'।',B(0x48):'॥'}
    digits=[chr(ord(zero)+i) for i in range(10)]
    for i,v in enumerate(digits):table[B(0x66+i)]=v
    # Preserve the additive numeral signs where a target lacks an exact sign.
    for i in range(1,10):table[B(0x51+i)]=digits[i]
    for b in ASSIGNED:
        if b not in table:table[b]=b
    if code in ('Taml','Gran'):
        table.update({B(0x5b):'௰',B(0x64):'௱',B(0x65):'௲'})
        for n in range(2,10):table[B(0x5a+n)]=digits[n]+'௰'
    return table
def render_as_text(fam,stored):
    """Reference spelling for testing, never used by the font switch."""
    if fam=='Brahmi':return stored
    from symbols import SVASTI, OM_FORMS
    table=project(fam)
    if fam in OM_FORMS:table[SVASTI]=OM_FORMS[fam]
    from nextfonts import LINEAR,spell
    if FAMILIES[fam][1] in LINEAR:return spell(FAMILIES[fam][1],stored,table)
    if fam!='Malayalam-Brahmi':
        import re
        from regional import reference
        known=''.join(c for c in CONS if table[c]!=c)
        absent=''.join(c for c in CONS+IV if table[c]==c)
        pattern=('['+absent+']['+''.join(DV+MOD+[H,PULLI])+']*|' if absent else '')
        pattern+='['+known+'](?:'+H+'['+known+'])*(?:['+H+PULLI+'])?|.'
        def segment(m):
            seq=m.group()
            if seq[0] in absent:return seq
            if seq[0] in known and fam in EXTRA:
                text=reference(FAMILIES[fam][1],seq,table)
                if text:return text
            return ''.join(table.get(c,c) for c in seq)
        return re.sub(pattern,segment,stored,flags=re.S)
    if fam=='Malayalam-Brahmi':
        from mapping import CHILLU
        for a,b in CHILLU.items():stored=stored.replace(encode(a)+PULLI,b)
    return ''.join(table.get(c,c) for c in stored)

# Frequent extended conjuncts. Unlisted longer sequences break into smaller
# units with an explicit virama. These are generative syllable rules, not words.
EXTENDED='''ക്ഷ്മ ക്ഷ്യ ക്ഷ്ര ക്ഷ്വ ജ്ഞ്യ ജ്ഞ്ര ക്ത്ര ക്ത്യ ക്ത്വ ക്ത്ത ക്ത്ര്യ ക്ര്യ ക്ര്വ ക്ക്യ ക്ക്ര ക്ക്വ ക്ല്യ
ഗ്ധ്യ ഗ്ധ്ര ഗ്ര്യ ഗ്ഗ്ര ങ്ക്ര ങ്ക്ല ങ്ക്ഷ ങ്ഗ്യ ങ്ഗ്ര ച്ഛ്ര ജ്ജ്വ ജ്ജ്ഞ ജ്ഞ്യ ഞ്ച്യ ഞ്ജ്യ
ട്ട്യ ട്ര്യ ഡ്ഢ്യ ന്ത്യ ന്ത്ര ന്ത്വ ന്ത്ര്യ ന്ദ്ര ന്ദ്ര്യ ന്ദ്യ ന്ധ്യ ന്ധ്ര ന്ധ്വ ന്ഥ്യ ന്ഥ്ര ന്ന്യ ന്മ്യ
ണ്യ്യ ണ്ട്ര ണ്ഡ്യ ണ്ഡ്ര ണ്ണ്യ ത്ത്യ ത്ത്വ ത്ത്ര ത്ഥ്യ ത്ര്യ ത്സ്യ ത്സ്ന ത്സ്വ ത്മ്യ ത്ര്വ
ദ്ഭ്യ ദ്ഭ്ര ദ്ധ്യ ദ്ധ്വ ദ്ദ്യ ദ്ദ്വ ദ്ദ്ര ദ്ഗ്ര ദ്ഗ്ധ ദ്വ്യ ദ്ര്യ ധ്ര്യ ധ്വ്യ
പ്പ്ര പ്പ്യ പ്ത്യ പ്ത്ര പ്ന്യ പ്ര്യ ബ്ര്യ ബ്ദ്യ ബ്ധ്യ ബ്ര്വ മ്പ്ര മ്പ്ല മ്ബ്ര മ്ബ്യ മ്ഭ്ര മ്ഭ്യ മ്മ്യ
ര്ക്ക ര്ക്ഷ ര്ക്ത ര്ക്ര ര്ഗ്യ ര്ങ്ഗ ര്ച്ച ര്ജ്യ ര്ഥ്യ ര്ത്യ ര്ത്ര ര്ദ്ധ ര്ദ്യ ര്ദ്ര ര്ന്ത ര്പ്പ ര്പ്ര
ര്ഭ്യ ര്മ്മ ര്മ്യ ര്ഷ്ട ര്ഷ്യ ര്സ്ത ര്ഹ്യ ല്ക്ക ല്പ്പ ല്പ്ര ല്ല്യ വ്വ്യ
ശ്ച്യ ശ്ര്യ ശ്ശ്ര ശ്ച്ര ശ്വ്യ ഷ്ട്ര ഷ്ട്ര്യ ഷ്ട്യ ഷ്ട്വ ഷ്ണ്യ ഷ്പ്ര ഷ്ഠ്യ ഷ്ഠ്ര ഷ്മ്യ
സ്ക്ര സ്ക്യ സ്ക്വ സ്ക്ഷ സ്ഖ്യ സ്ത്ര സ്ത്യ സ്ത്വ സ്ത്ര്യ സ്ഥ്യ സ്പ്ര സ്പ്ല സ്പ്യ സ്മ്യ സ്ന്യ സ്ര്യ സ്ര്വ സ്വ്യ ഹ്മ്യ ഹ്ന്യ ഹ്ര്യ ഹ്ല്യ'''.split()
SAMPLES=['കി','മലയാളം','മഴ','കേരളം','ലിപി','രവി','ഭാരതം','ബ്രാഹ്മി','ക്ഷേത്രം','ശ്രീ','നമസ്കാരം','കോഴിക്കോട്','രാമ','സംസ്കൃതം','നദി','കവി','അക്ഷരം']
if __name__=='__main__':
    from fontTools.ttLib import TTFont
    for f in FAMILIES:
        c=TTFont(source(f)).getBestCmap()
        t=project(f)
        assert sorted(t)==ASSIGNED
        missing=sorted({j for v in t.values() for j in v if ord(j) not in c and ord(j)<0x11000 or ord(j)>0x1107f and ord(j) not in c})
        print(f,len(t),missing,' '.join(render_as_text(f,encode(s)) for s in ['കി','ഭാരതം','രവി','ബ്രാഹ്മി','ക്ഷേത്രം','മഴ']))
