"""Candidate orthographic views. The source of truth is the stored Brahmi string.
Each row follows the order of IV, DV, CONS and MOD in profiles.py.
preserve.strict removes candidate spellings without a direct counterpart.
"""
import nextfonts
EXTRA={
    'Tigalari-Brahmi':('Tulu-Tigalari','Tutg','tcy'),
    'Meitei-Brahmi':('Meetei Mayek','Mtei','mni'),
    'Ahom-Brahmi':('Ahom','Ahom','aho'),
    'Chakma-Brahmi':('Chakma','Cakm','ccp'),
    'Sylheti-Brahmi':('Syloti Nagri','Sylo','syl'),
    'Lepcha-Brahmi':('Lepcha','Lepc','lep'),
    'Limbu-Brahmi':('Limbu','Limb','lif'),
    'Tibetan-Brahmi':('Tibetan','Tibt','bo'),
    'Saurashtra-Brahmi':('Saurashtra','Saur','saz'),
    'Tirhuta-Brahmi':('Tirhuta','Tirh','mai'),
    'Kannada-Brahmi':('Kannada','Knda','kn'),
    'Gujarati-Brahmi':('Gujarati','Gujr','gu'),
    'Odia-Brahmi':('Odia','Orya','or'),
}
EXTRA.update(nextfonts.MORE)
def upstream(fam):
    name,sc,_=EXTRA[fam]
    if sc in nextfonts.FILES:return nextfonts.FILES[sc]
    if sc=='Tutg':return 'Mallige_Unicode_v2.ttf'
    typ='Serif' if sc in ('Tibt','Ahom') else 'Sans'
    return 'Noto'+typ+('Oriya' if sc=='Orya' else name.replace(' ',''))+'-Regular.ttf'

def points(base,s):
    result=''
    for item in s.split():
        bounds=[int(a,16) for a in item.split('-')]
        result+=''.join(chr(base+i) for i in range(bounds[0],bounds[-1]+1))
    return result

def row(base,iv,dv,cons,marks,vir,zero,stops):
    letters=lambda s:points(base,s)
    vs=letters(dv)
    vowels=letters(iv) if isinstance(iv,str) else [chr(base+iv)]+[chr(base+iv)+m for m in vs[1:]]
    return (vowels,vs,letters(cons),letters(marks),letters(vir),None if zero is None else chr(base+zero),
            stops if stops=='।॥' else letters(stops))
def data(sc):
    if sc in nextfonts.FILES:return nextfonts.data(sc)
    if sc=='Tutg':
        return row(0x11300,'80-89 8b 8e 90 91 8b 90','b8 b8-c0 c2 c5 c7 c8 c2 c7',
                   '92-b3 b5 b4 a5 b3','ca cc cd','ce',None,'d4 d5')
    if sc=='Knda':
        return ('ಅಆಇಈಉಊಋೠಌೡಏಐಓಔಎಒ','ಾಾಿೀುೂೃೄೢೣೇೈೋೌೆೊ',
                'ಕಖಗಘಙಚಛಜಝಞಟಠಡಢಣತಥದಧನಪಫಬಭಮಯರಲವಶಷಸಹಳೞಱನಳ','ಁಂಃ','್','೦','।॥')
    if sc in ('Gujr','Orya'):
        offset=0x180 if sc=='Gujr' else 0x200
        return (*(''.join(chr(ord(c)+offset) for c in chars) for chars in (
            'अआइईउऊऋॠऌॡएऐओऔएओ','ाािीुूृॄॢॣेैोौेो','कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळळरनळ','ँंः','्','०')),'।॥')
    if sc=='Saur':
        return row(0xa800,'82-8b 8d 8e 90 91 8c 8f','b5 b5-bd bf c0 c2 c3 be c1',
                   '92-b3 b3 ac a5 b3','c5 80 81','c4',0xd0,'ce cf')
    if sc=='Tirh':
        return row(0x11400,'81-8e 8b 8d','b0 b0-b9 bb bd be ba bc',
                   '8f-af aa aa a9 a2 aa','bf c0 c1','c2',0xd0,'।॥')
    if sc=='Mtei':
        iv,dv,c,_,h,d,p=row(0xab00,0xd1,'e5 e5 e4 e4 e8 e8 e4 e4 e8 e8 e6 e9 e3 e7 e6 e3',
                   'c0 c8 d2 d8 c9 c6 c6 d6 d3 c5 c7 ca d7 d9 c5 c7 ca d7 d9 c5 c4 d0 d5 da c3 cc d4 c2 cb c1 c1 c1 cd c2 c2 d4 c5 c2',
                   'ea ea ea','ed',0xf0,'eb eb')
        iv[2:6]=['ꯏ','ꯏ','ꯎ','ꯎ']
        return iv,dv,c,'ꯪꯪ\uaaf5',h,d,p
    if sc=='Sylo':
        iv,dv,c,_,h,d,p=row(0xa800,'00 00 01 01 03 03 01 01 03 03 04 04 05 05 04 05',
                   '23 23 24 24 25 25 24 24 25 25 26 26 27 27 26 27',
                   '07-0a 18 0c-0f 18 10-13 18 14-1d 0e 1e 1f 1b 21 21 21 22 1f 1f 20 18 1f','0b 0b 0b','06',None,'।॥')
        return iv,dv,c,['ꠋ','ꠋ','ꠢ꠆'],h,d,p
    if sc=='Cakm':
        iv,dv,c,m,h,d,p=row(0x11100,0x03,'45 45 28-2b 28-2b 2c-2f 2c 2e',
                   '07-1f 21-25 25 25 26 44 44 22 1a 44','00-02','34',0x36,'41 42')
        iv[0:6]=['𑄃𑄧','𑄃','𑄄','𑄄𑄩','𑄅','𑄅𑄫']
        iv[10]=iv[14]='𑄆'
        return iv,dv,c,m,h,d,p
    if sc=='Ahom':
        iv,dv,c,_,h,d,p=row(0x11700,0x12,'21 21-25 22-25 26 29 28 27 26 28',
                   '00 01 15 17 02 0b 0b 0a 19 10 04 0c 13 14 03 04 0c 13 14 03 06 07 08 18 09 0a 0d 0e 08 0f 0f 0f 11 0e 0e 0d 03 0e',
                   '2a 2a 2a','2b',0x30,'3c 3d')
        return iv,dv,c,['𑜪','𑜪','𑜑𑜫'],h,d,p
    if sc=='Limb':
        return row(0x1900,0,'20 20 21 21 22 22 21 21 22 22 23-28',
                   '01-0f 0b-1c 17 17 16 0f 17','32 32 39','3b',0x46,'')
    if sc=='Lepc':
        return row(0x1c00,0x23,'26 26 27 27 2a 2b 27 27 2a 2b 2c 2c 29 29 2c 28',
                   '00 02 03 03 05 06 07 08 08 09 4d 4e 4f 4f 0d 0a 0b 0c 0c 0d 0e 10 13 13 15 1a 1b 1c 1f 21 21 20 1d 1c 1c 1b 0d 1c',
                   '36 35 1d','',0x40,'3b 3c')
    if sc=='Tibt':
        return row(0xf00,0x68,'71 71-7d 7a 7c',
                   '40-44 59-5c 49 4a-58 61-63 5d 64-67 63 63 62 53 63','82 7e 7f','84',0x20,'0d 0e')
    raise KeyError(sc)
def make_table(sc):
    from profiles import B,IV,DV,CONS,MOD,H,PULLI,ASSIGNED
    iv,dv,cc,mm,h,digit,stops=data(sc)
    table={b:b for b in ASSIGNED}
    for group,values in [(IV,iv),(DV,dv),(CONS,cc),(MOD,mm)]:
        table.update(zip(group,values,strict=True))
    if h or sc in nextfonts.EXPLICIT:table[H]=table[PULLI]=h if h!=H else H
    if h==H:table[PULLI]=PULLI
    if sc=='Sylo':table[PULLI]='꠬'
    if stops:table[B(0x47)],table[B(0x48)]=stops
    if digit:
        for i in range(10):
            table[B(0x66+i)]=chr(ord(digit)+i)
            if i:table[B(0x51+i)]=chr(ord(digit)+i)
    return table

MEDIALS={'Ahom':{'𑜍':'𑜞','𑜎':'𑜝'},'Limb':{'ᤕ':'ᤩ','ᤖ':'ᤪ','ᤘ':'ᤫ'},'Lepc':{'ᰚ':'ᰤ','ᰛ':'ᰥ'}}
LONSUM=dict(zip('ꯀꯂꯃꯄꯅꯇꯉꯏ','ꯛꯜꯝꯞꯟꯠꯡꯢ',strict=True))
def join(sc,letters,killer):
    if sc=='Gonm':return chr(0x11d45).join(letters)
    if sc=='Tibt':return letters[0]+''.join(chr(ord(c)+0x50) for c in letters[1:])
    if sc in MEDIALS:
        s=letters[0]
        for c in letters[1:]:
            if c in MEDIALS[sc]:s+=MEDIALS[sc][c]
            elif sc=='Lepc':return None # retain an explicit Brahmi virama
            else:s+=killer+c
        return s
    return {'Cakm':'𑄳','Tutg':chr(0x113d0)}.get(sc,killer).join(letters)
def terminal(sc,s,mark):
    if sc=='Lepc':return None
    if sc=='Mtei' and len(s)==1 and s in LONSUM:return LONSUM[s]
    return s+mark
def reference(sc,seq,table):
    """Native spelling of a single input cluster, for verification."""
    from profiles import CONS,H,PULLI
    if sc in nextfonts.LINEAR:return nextfonts.spell(sc,seq,table)
    i=1
    if seq[0] not in CONS:return ''.join(table[c] for c in seq)
    while i+1<len(seq) and seq[i]==H and seq[i+1] in CONS:i+=2
    s=join(sc,[table[c] for c in seq[:i:2]],table[H])
    if not s:return None
    if seq[i:] in (H,PULLI):return terminal(sc,s,table[seq[i]])
    return s+''.join(table[c] for c in seq[i:])

