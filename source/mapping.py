"""Encoding conventions for Malayalam-Brahmi. All keys belong to the Brahmi block."""
from unicodedata import normalize, name

CONSONANTS = "കഖഗഘങചഛജഝഞടഠഡഢണതഥദധനപഫബഭമയരലവശഷസഹളഴറഩ"
VOWELS = "അആഇഈഉഊഋൠഌൡഏഐഓഔ"
SIGNS = "ാിീുൂൃൄൢൣേൈോൗെൊ"
VIR = "്"
PULLI = chr(0x11070)
CHILLU = dict(zip("ണനരലളകമയഴ", "ൺൻർൽൾൿൔൕൖ", strict=True))

def block(start, chars):
    return {chr(0x11000 + start + n): c for n, c in enumerate(chars)}

# Preference order matters. Alternate forms below are accepted on input.
MAP = {
    **block(0x00, "ഁംഃ"),
    **block(0x05, VOWELS),
    **block(0x13, CONSONANTS),
    **block(0x38, "ാ"),
    **block(0x3a, "ിീുൂൃൄൢൣേൈോൗ്"),
    **block(0x47, "।॥"),
    **block(0x66, "൦൧൨൩൪൫൬൭൮൯"),
    **block(0x71, "എഒെൊ"),
    **block(0x39, "ാ"),
    **block(0x75, "ള"),
    **block(0x52, "൧൨൩൪൫൬൭൮൯൰"),
    **block(0x64, "൱൲"),
}
# Historic tens use the Malayalam multiplier followed by the sign for ten.
TENS={chr(0x1105A+i):chr(0xD66+i)+"൰" for i in range(2,10)}
KEEP={chr(i) for i in (0x11003,0x11004,*range(0x11049,0x1104E),0x1107F)}
JOINER=chr(0x1107F)
PRODUCTS={a+JOINER+b:MAP[b]+MAP[a]
          for a in block(0x64,'൱൲') for b in block(0x52,'൧൨൩൪൫൬൭൮൯')}
ENC = {m: b for b, m in reversed(MAP.items())}
ENC.update({ch: ENC[c] + PULLI for c,ch in CHILLU.items()})
ENC["ൌ"] = ENC["ൗ"]   # use the contemporary single-sign spelling
for c in "ർൽൾൺൻ":
    assert len(ENC[c]) == 2
assert len(CONSONANTS)==37 and ENC["ഴ"] == chr(0x11035)

def encode(text):
    """Encode Malayalam input. Do not silently drop unsupported characters."""
    text = normalize("NFC", text)
    for c, ch in CHILLU.items():
        text = text.replace(c+VIR+"\u200d", ch)
    out=[]
    for c in text:
        if c in ENC:
            out.append(ENC[c])
        elif 0xD00 <= ord(c) < 0xD80:
            raise ValueError(f"Unsupported Malayalam character U+{ord(c):04X} {name(c,'')}")
        else:
            out.append(c)
    return ''.join(out)

if __name__=="__main__":
    import sys
    try:
        if len(sys.argv)>1:
            print(encode(" ".join(sys.argv[1:])))
        else:
            for line in sys.stdin:
                print(encode(line),end="")
    except ValueError as err:
        sys.exit(str(err))
