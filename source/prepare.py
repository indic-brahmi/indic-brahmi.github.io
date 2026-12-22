"""Produce the static, quadratic source faces used by the compiler."""
from pathlib import Path
from fontTools.ttLib import TTFont,newTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.fontBuilder import FontBuilder
from fontTools.varLib.instancer import instantiateVariableFont
from shutil import copyfile
here=Path(__file__).resolve().parent
up=here/'upstream'
def convert(path):
    f=TTFont(path,recalcTimestamp=False)
    if 'fvar' in f:
        instantiateVariableFont(f,{'wght':400},inplace=True)
        if 'STAT' in f:del f['STAT']
    if 'CFF ' in f:
        order=f.getGlyphOrder()
        glyphs=f.getGlyphSet()
        outlines={}
        for n in order:
            pen=TTGlyphPen(None)
            glyphs[n].draw(Cu2QuPen(pen,max_err=0.75,reverse_direction=True))
            outlines[n]=pen.glyph()
        del f['CFF ']
        f.sfntVersion='\x00\x01\x00\x00'
        fb=FontBuilder(font=f)
        fb.isTTF=True
        fb.setupMaxp()
        fb.setupGlyf(outlines)
        f['post'].formatType=3.0
        for n in order:
            if outlines[n].numberOfContours:f['hmtx'][n]=(f['hmtx'][n][0],outlines[n].xMin)
    # Distinguish the static/converted intermediate from the original.
    label='IB '+f['name'].getDebugName(1)+' Reference'
    for k in [1,3,4,6,16]:
        f['name'].removeNames(nameID=k)
        f['name'].setName(label.replace(' ','') if k==6 else label,k,3,1,0x409)
    f.save(up/('IB'+path.stem[4:]+'.ttf'))
if __name__=='__main__':
    for script in 'GunjalaGondi MasaramGondi NagMundari WarangCiti OlChiki SoraSompeng Wancho'.split():
        path,=(here.parent/'research/native').glob('NotoSans'+script+'-Regular.*tf')
        if script in ('GunjalaGondi','MasaramGondi','NagMundari'):convert(path)
        else:copyfile(path,up/path.name)

