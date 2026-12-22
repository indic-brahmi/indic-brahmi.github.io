"""Dedicated script views. A dash means retain the input Brahmi outline.
Sixteen vowels follow IV in profiles.py. The 38 consonants are in CONS order.
Qaaa is a project-private label. Kodava keys are internal design slots.
"""
MORE={
 'Masaram-Gondi-Brahmi':('Masaram Gondi','Gonm','gon'),
 'Gunjala-Gondi-Brahmi':('Gunjala Gondi','Gong','gon'),
 'Warang-Citi-Brahmi':('Warang Citi','Wara','hoc'),
 'Ol-Chiki-Brahmi':('Ol Chiki','Olck','sat'),
 'Nag-Mundari-Brahmi':('Nag Mundari','Nagm','unr'),
 'Ol-Onal-Brahmi':('Ol Onal','Onao','unr'),
 'Tolong-Siki-Brahmi':('Tolong Siki','Tols','kru'),
 'Sora-Sompeng-Brahmi':('Sora Sompeng','Sora','srb'),
 'Kodava-Brahmi':('Kodava Lipi','Qaaa','kfa'),
 'Wancho-Brahmi':('Wancho','Wcho','nnp'),
 'Tangsa-Brahmi':('Tangsa','Tnsa','nst'),
 'Toto-Brahmi':('Toto','Toto','txo'),
}
FILES={k:('IBSans' if k in ('Gonm','Gong','Nagm') else 'NotoSerif' if k in ('Onao','Toto') else 'NotoSans')+s.replace(' ','')+'-Regular.ttf' for s,k,l in MORE.values()}
FILES.update(Tols='IBTolongSikiDraft.ttf',Qaaa='IBKodavaDraft.ttf')
# Spelling as base + optional full letter, without a conjunct stage.
LINEAR=set(FILES)-{'Gonm','Gong'}
EXPLICIT=LINEAR-{'Sora','Qaaa'}
def data(sc):
    from profiles import IV,DV,CONS,MOD,H
    def row(base,v,c,zero,m='- - -',d=None,vir=None,stops=''):
        def parse(seq,keys):
            return [key if part=='-' else ''.join(chr(base+int(x,16)) for x in part.split('+'))
                    for key,part in zip(keys,seq.split(),strict=True)]
        a=v.split()
        if d is None:d=' '.join([a[1],*a[1:]])
        return (parse(v,IV),parse(d,DV),parse(c,CONS),parse(m,MOD),
                ('' if sc in EXPLICIT else H) if vir is None else chr(base+vir),
                None if zero is None else chr(base+zero),stops)
    if sc=='Gonm':
        return row(0x11d00,'00 01 02 03 04 05 - - - - 06 08 09 0b - -',
          '0c 0d 0e 0f 10  11 12 13 14 15  16 17 18 19 1a  1b 1c 1d 1e 1f  20 21 22 23 24  25 26 27 28 29 2a 2b 2c 2d - - - 2d',
          0x50,'- 40 41','31 31 32 33 34 35 36 - - - 3a 3c 3d 3f - -',0x44)
    if sc=='Gong':
        return row(0x11d00,'60 61 62 63 64 65 - - - - 67 68 6a 6b - -',
          '71 72 76 77 84  7b 7c 80 81 -  7d 7e 82 83 -  73 74 78 79 7a  85 86 6e 6f 70  6c 88 75 6d - - 89 87 7f - - - 7f',
          0xa0,'- 95 96','8a 8a 8b 8c 8d 8e - - - - 90 91 93 94 - -',0x97)
    if sc=='Wara':
        return row(0x11800,'c1 - c2 c6 c3 c7 - - - - c8 - c9 - - -',
          'cc - cb - ca  cf - ce - cd  d2 - d1 - d0  d5 - d4 - d3  d8 - d7 - d6  c5 dc da - - dd de d9 - - - - -',0xe0)
    if sc=='Olck':
        return row(0x1c00,'5a 5f 64 64+7b 69 69+7b - - - - 6e - 73 - - -',
          '60 - 5c - 5d  6a - 61 - 67  74 - 70 - 6c  5b - 6b - 71  6f - 75 - 62  6d 68 5e 76 - - 65 66 - - - - -',0x50)
    if sc=='Nagm':
        return row(0x1e400,'d5 - da - df - - - - - e4 - d0 - - -',
          'e2 - e6 - d4  e0 - d6 - d8  e9 - dc - e5  dd - e1 - e8  d1 - d7 - e7  d3 e3 d2 - - - db de ea - - - ea',0xf0)
    if sc=='Onao':
        return row(0x1e500,'d6 - dc - e2 - - - - - e8 - d0 - - -',
          'e3 - ed - d2  eb - e5 - e6  df - e4 - ec  dd - e0 - e1  de - d8 - d1  d5 e7 da - - - e9 ea - - - - -',0xf1)
    if sc=='Tols':
        return row(0x11d00,'b4 b5 b0 b0+d9 b2 b2+d9 - - - - b1 - b3 - - -',
          'ca cb cc cd ce  c5 c6 c7 c8 c9  c0 c1 c2 c3 c4  bb bc bd be bf  b6 b7 b8 b9 ba  cf d0 d1 d2 - - d4 d5 - - - - -',None)
    if sc=='Sora':
        return row(0x11000,'e2 - e4 - e5 - - - - - e3 - e6 - e7 -',
          'df - d5 - d7  d3 - e0 - e1  - - - - -  d1 - d4 - d9  db - d2 - d6  dc dd d8 da - - d0 - - - - - -',0xf0)
    if sc=='Wcho':
        return row(0x1e200,'c1 c0 dc - de - - - - - db - d5 d6 - -',
          'd4 d9 c5 - dd  c3 - d0 - e9  - - - - -  cb cc c4 - c9  ca c7 c2 - d8  c6 d7 c8 d3 cf - ce da - - - - -',0xf0)
    if sc=='Tnsa':
        return row(0x16a00,'74 - 80 - 84 - - - - - 7c - 70 - - -',
          'a0 a1 a2 b7 a3  b5 bd - - a8  - - - - -  b0 b9 b1 bc ac  a7 a9 aa - ab  a5 b2 ae - b4 - a4 ad - - - - -',0xc0)
    if sc=='Toto':
        return row(0x1e200,'ad - a1 - a5 - - - - - a6 - aa - - -',
          '94 - 95 - 98  - 9a 9d - -  - - - - -  92 - 93 - 97  90 - 91 - 96  9b 9f a0 - - - 99 9e - - - - -',None)
    if sc=='Qaaa':
        from drafts import kodava
        return kodava(row)
    raise KeyError(sc)

def spell(sc,seq,table):
    from profiles import IV,CONS,DV,H,PULLI,MOD
    out=[]
    i=0
    while i<len(seq):
        c=seq[i]
        i+=1
        out.append(table.get(c,c))
        nxt=seq[i:i+1]
        if c not in CONS:continue
        if table[c]==c:
            while i<len(seq) and seq[i] in DV+MOD+[H,PULLI]:
                out.append(seq[i])
                i+=1
        elif nxt in DV+[H,PULLI]:
            out.append(table[nxt])
            i+=1
        elif sc in EXPLICIT:out.append(table[IV[0]])
    return ''.join(out)

