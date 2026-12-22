"""First-pass monoline outlines for two display views. No external font required.
The design grid uses y down. Both drafts are development references, not a new
encoding. Only the compiler reads the Kodava private-use keys.
"""
from pathlib import Path
from math import hypot,cos,sin,pi
from fontTools.svgLib.path import parse_path
from fontTools.pens.basePen import BasePen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.pens.boundsPen import BoundsPen
HERE=Path(__file__).resolve().parent
def kodava(row):
    # Independent and attached shapes have separate internal slots.
    return row(0xe000,'00 01 02 03 04 05 - - - - 0a 0b 0c - 0e 0f',
      '20 21 22 23 24  25 26 27 28 29  2a 2b 2c 2d 2e  2f 30 31 32 33  34 35 36 37 38  39 3a 3b 3c 3d 3e 3f 40 41 - - - 41',
      None,'- 50 51','11 11 12 13 14 15 - - - - 1a 1b 1c - 1e 1f',0x52)

class CenterLines(BasePen):
    def __init__(self):
        super().__init__(None)
        self.lines=[]
    def _moveTo(self,p):self.lines.append([p])
    def _lineTo(self,p):self.lines[-1].append(p)
    def _curveToOne(self,b,c,d):
        a=self.lines[-1][-1]
        for i in range(1,17):
            u=i/16
            v=1-u
            self._lineTo(tuple(v**3*x+3*u*v*v*y+3*u*u*v*z+u**3*w for x,y,z,w in zip(a,b,c,d)))
    def _qCurveToOne(self,b,c):
        a=self.lines[-1][-1]
        for i in range(1,13):
            u=i/12
            self._lineTo(tuple((1-u)**2*x+2*u*(1-u)*y+u*u*z for x,y,z in zip(a,b,c)))
    def _closePath(self):self._lineTo(self.lines[-1][0])

def draw(path,thickness=12,rounded=True,shift=0,adv=None):
    # An @ x y rx ry item specifies a ring on the same grid.
    layers=[]
    def polygon(pts,inside=False):
        area=sum(a*d-b*c for (a,b),(c,d) in zip(pts,pts[1:]+pts[:1]))
        if (area<0)!=inside:pts.reverse()
        layers.append(pts)
    half=thickness/2
    def oval(cx,cy,rx,ry,inside=False):
        polygon([(cx+rx*cos(i*pi/20),cy+ry*sin(i*pi/20)) for i in range(40)],inside)
    body,*circles=path.split('@')
    for s in circles:
        x,y,a,b=map(float,s.split())
        oval(x,y,a+half,b+half)
        if a>half and b>half:oval(x,y,a-half,b-half,True)
    pen=CenterLines()
    if body.strip():parse_path(body,pen)
    for line in pen.lines:
        pts=[p for i,p in enumerate(line) if not i or p!=line[i-1]]
        ns=[]
        for (a,b),(c,d) in zip(pts,pts[1:]):
            h=hypot(c-a,d-b)
            ns.append(((b-d)/h,(c-a)/h))
        if not ns:continue
        side1=[];side2=[]
        for j,(x,y) in enumerate(pts):
            a,b=ns[max(0,j-1)]
            c,d=ns[min(len(ns)-1,j)]
            f=half/max(.45,1+a*c+b*d)
            dx=(a+c)*f;dy=(b+d)*f
            if not rounded and j in (0,len(pts)-1):
                d0=half if j else -half
                x+=d0*b;y-=d0*a
            side1.append((x+dx,y+dy))
            side2.append((x-dx,y-dy))
        polygon(side1+side2[::-1])
        if rounded:
            for x,y in (pts[0],pts[-1]):oval(x,y,half,half)
    x0=min(x for s in layers for x,y in s)
    x1=max(x for s in layers for x,y in s)
    outline=TTGlyphPen(None)
    for p in layers:
        xy=[(round(60+(x-x0+shift)*6.5),round((99-y)*6.5)) for x,y in p]
        outline.moveTo(xy[0])
        for item in xy[1:]:outline.lineTo(item)
        outline.closePath()
    return outline.glyph(),(round(120+(x1-x0)*6.5) if adv is None else adv,round(60+shift*6.5))

def font(label,base,paths,filename,rounded):
    fb=FontBuilder(1000,isTTF=True)
    fb.font.recalcTimestamp=False
    fb.font['head'].created=fb.font['head'].modified=3880569600
    cmap={32:'space'}
    glyphs={'.notdef':draw('@ 50 50 26 39',9)[0],'space':Glyph()}
    metrics={'.notdef':(520,60),'space':(280,0)}
    for index,path in paths.items():
        n=f'uni{index:04X}'
        cmap[base+index]=n
        kwargs={}
        if base==0xe000 and index==0x52:kwargs.update(shift=-83,adv=0)
        glyphs[n],metrics[n]=draw(path,11.5 if rounded else 12.5,rounded,**kwargs)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1020,descent=-370)
    fb.setupNameTable(dict(familyName=label,styleName='Regular',uniqueFontIdentifier=label+' 0.1',
        fullName=label,psName=label.replace(' ',''),version='Version 0.100',
        copyright='Copyright 2026 Indic Brahmi contributors',designer='Indic Brahmi contributors',
        licenseDescription=(HERE.parent/'OFL.txt').read_text(),licenseInfoURL='https://openfontlicense.org/'))
    fb.setupOS2(sTypoAscender=1020,sTypoDescender=-370,sTypoLineGap=0,usWinAscent=1100,usWinDescent=400)
    fb.setupPost()
    fb.setupMaxp()
    fb.save(HERE/'upstream'/filename)

def tolong_shapes():
    u='M12 9 C-9 122 103 122 82 9'
    w='M15 8 C-8 102 48 124 51 52 C55 125 114 99 87 8'
    cap='M10 91 C-7 -20 104 -20 86 91'
    t='M14 86 C-5 -18 98 -17 84 91'
    d='M15 82 Q42 116 49 54 C58 122 110 49 74 10'
    tt=cap+' M57 10 L57 66 Q57 91 86 91 M69 57 L97 57'
    dd=cap+' M39 10 L39 66 Q39 91 10 91 M0 57 L27 57'
    c=cap+' M10 91 L42 61'
    j=cap+' M86 91 L54 61 L54 91'
    k='M22 8 C-12 53 18 124 47 54 C79 -24 111 52 78 92'
    return {
      0xb0:'M12 94 L12 9 C50 -2 75 46 43 57 L1 57',
      0xb1:'M9 23 Q13 62 38 94 L69 9 @ 15 16 11 11',
      0xb2:'M9 14 C53 -11 59 29 29 43 C82 40 48 108 13 90 L65 13 @ 23 81 11 11',
      0xb3:'M6 9 C54 73 53 96 24 92 Q-5 87 24 55 L64 9',
      0xb4:'M1 28 Q6 9 30 9 L30 92',
      0xb5:'M1 10 L74 10 M21 10 L21 91 M69 10 L69 91',
      0xb6:u,0xb7:u+' @ 90 14 11 11',0xb8:u+' @ 4 14 11 11',0xb9:u+' @ 4 14 11 11 @ 90 14 11 11',
      0xba:'M14 16 C-4 123 38 103 51 68 C71 127 112 79 88 10 @ 13 15 11 11',
      0xbb:t+' @ 12 84 11 11',0xbc:t+' @ 12 84 11 11 @ 87 84 11 11',
      0xbd:d+' @ 14 81 11 11',0xbe:d+' @ 14 81 11 11 @ 78 12 11 11',
      0xbf:'M13 19 C-8 117 34 103 50 51 C69 -11 113 10 86 92 @ 9 15 11 11',
      0xc0:tt,0xc1:tt+' @ 10 84 11 11',0xc2:dd,0xc3:dd+' @ 86 84 11 11',
      0xc4:'M13 17 Q-3 57 51 45 C108 31 105 87 58 91 @ 11 16 11 11',
      0xc5:c,0xc6:c+' @ 88 85 11 11',0xc7:j,0xc8:j+' @ 88 85 11 11',
      0xc9:'M13 82 C-3 8 41 -14 51 50 C60 -11 106 7 91 91 @ 10 85 11 11',
      0xca:k,0xcb:k+' @ 82 86 11 11',0xcc:w,0xcd:w+' @ 90 13 11 11',
      0xce:'M14 85 C-8 37 44 54 65 53 C114 52 97 8 60 9 @ 11 84 11 11',
      0xcf:'M20 9 L13 47 C81 14 85 112 10 88',
      0xd0:'M10 10 Q78 60 45 84 Q28 98 13 82 Q-2 59 66 9',
      0xd1:'M12 92 L12 32 C12 -11 84 8 47 43 C93 44 74 106 34 89',
      0xd2:'M22 91 C-28 21 61 -23 49 21 Q47 34 32 41 C95 30 82 103 22 91',
      0xd4:'M10 10 C-7 125 101 117 88 35 C81 -10 23 11 38 40 Q43 52 60 49',
      0xd5:'M9 8 L9 91 M9 69 C21 14 82 26 72 85 @ 73 84 11 11',
      0xd9:'@ 10 31 3 3 @ 10 73 3 3',
    }
def kodava_shapes():
    # Angular pen construction. Parent vowels alternate with a length tail.
    length='M18 70 C40 69 42 35 20 37 C-4 40 4 94 37 92'
    a='M10 91 L10 39 C10 -2 75 -2 75 39 L75 91 L54 91 Q30 91 33 67 Q34 46 72 49'
    i='M75 91 L75 39 C75 -2 10 -2 10 39 L10 91 L30 91 Q55 91 52 67 Q50 46 11 49'
    u='M51 64 L11 64 L11 14 L68 14 L68 53 L20 92'
    e='M50 91 L24 91 Q6 91 6 70 L6 9 M6 37 L46 37'
    o='M6 77 Q64 111 52 48 L52 10 M6 43 L51 43'
    def longer(s,x):return s+f' M{x+17} 70 C{x+39} 69 {x+41} 35 {x+19} 37 C{x-5} 40 {x+3} 94 {x+36} 92'
    shapes={0:a,1:longer(a,86),2:i,3:longer(i,86),4:u,5:longer(u,79),
        10:longer(e,58),11:'M8 15 Q69 41 20 56 Q0 92 64 91 M14 34 L68 34',
        12:longer(o,63),14:e,15:o,0x11:length,
        0x12:'@ 14 77 14 14',0x13:length+' @ -19 77 14 14',
        0x14:'M6 67 L6 95 Q6 128 45 121 L45 75',0x15:longer('M6 67 L6 95 Q6 128 45 121 L45 75',56),
        0x1e:'M1 46 C42 26 42 85 1 65',0x1a:longer('M1 46 C42 26 42 85 1 65',37),
        0x1b:'M3 46 C42 17 42 92 3 65 @ 46 57 16 16',0x1f:'M4 87 Q-5 43 28 43 Q56 43 49 87',
        0x1c:longer('M4 87 Q-5 43 28 43 Q56 43 49 87',58),
        0x50:'@ 18 62 18 29',0x51:'@ 16 38 14 14 @ 16 78 14 14',0x52:'@ 0 119 13 13'}
    ka='M23 9 L23 89 L79 89 M3 38 L80 38'
    ca='M72 9 L11 9 L11 90 L67 90 L52 42 L80 42'
    ta='M11 9 L11 90 L67 90 L52 42 L80 42'
    tha='M5 10 L36 90 L61 10 L83 10'
    pa='M5 90 L35 11 L61 90 L83 90'
    for row,base in enumerate([ka,ca,ta,tha,pa]):
        g=0x20+row*5
        asp=' M16 119 L40 106 L65 119'
        voiced=base+[' M35 14 L35 85',' M49 58 L75 58',' M49 58 L75 58',' M55 55 L83 55',' M53 55 L82 55'][row]
        shapes[g]=base
        shapes[g+1]=base+asp
        shapes[g+2]=voiced
        shapes[g+3]=voiced+asp
        shapes[g+4]=('M23 9 L23 89 L79 89' if row==0 else base)+' @ 36 -15 12 12'
    shapes.update({0x39:'M7 90 L7 37 C7 0 61 0 61 37 L61 90 L84 90',
        0x3a:'M7 90 L7 37 C7 0 61 0 61 37 L61 90 L84 90 M60 59 L84 59',
        0x3b:'M37 62 L37 8 L65 8 @ 37 61 29 29',
        0x3c:'M34 55 L84 55 L84 9 @ 34 54 29 35',
        0x3d:'M59 51 L83 51 @ 32 51 28 39 @ 32 51 10 15',
        0x3e:'M36 90 L77 90 @ 32 51 28 39 @ 32 51 10 15',
        0x3f:'M36 90 L77 90 M15 119 L40 106 L64 119 @ 32 51 28 39 @ 32 51 10 15',
        0x40:'M11 90 L11 37 C11 -3 73 -3 73 37 L73 90 M3 52 L81 52',
        0x41:'M2 51 L81 51 @ 41 51 31 40'})
    return shapes
if __name__=='__main__':
    font('IB Tolong Siki Draft',0x11d00,tolong_shapes(),'IBTolongSikiDraft.ttf',True)
    font('IB Kodava Draft',0xe000,kodava_shapes(),'IBKodavaDraft.ttf',False)

