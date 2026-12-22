"""Build the editor and separate About page with their fonts embedded."""
import base64, json
from html import escape
from profiles import project,FAMILIES,ROOT,HERE,OUT,encode
from mapping import ENC,CHILLU
from desktop import font_bundle
from unicode_maps import conversion_tables

download_icon=('<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" '
               'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
               '<path d="M10 2v10m-4-4 4 4 4-4M3 12v4a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-4"/></svg>')

examples=[('ki','കി'),('ka kha ga gha','ക ഖ ഗ ഘ'),('ka ki k','ക കി ക്'),('lipi','ലിപി'),('ravi','രവി'),('bhārata','ഭാരത'),
          ('kṣētra','ക്ഷേത്ര'),('maḻa','മഴ'),('malayāḷaṁ','മലയാളം'),('śrī','ശ്രീ'),
          ('namaskāraṁ','നമസ്കാരം')]
descriptions={'Grandhi-Brahmi':'Grantha','Gurumukhi-Brahmi':'Gurmukhi',
              'Assamese-Brahmi':'Assamese','Nagari-Brahmi':'Devanagari'}
# Search terms only. The selected family and the stored Brahmi text stay unchanged.
aliases={'Nagari-Brahmi':'Hindi Marathi Nepali', 'Grandhi-Brahmi':'Sanskrit',
         'Gurumukhi-Brahmi':'Punjabi', 'Bengali-Brahmi':'Bangla',
         'Meitei-Brahmi':'Manipuri Meitei Mayek', 'Tirhuta-Brahmi':'Maithili Mithilakshar',
         'Odia-Brahmi':'Oriya', 'Warang-Citi-Brahmi':'Ho',
         'Ol-Chiki-Brahmi':'Santali Santhali', 'Ol-Onal-Brahmi':'Bhumij',
         'Tolong-Siki-Brahmi':'Kurukh', 'Kodava-Brahmi':'Kodava Lipi'}

def main():
    raw=(HERE/'specimen.html.in').read_text(encoding='utf8')
    about=(HERE/'about.html.in').read_text(encoding='utf8')
    ofl=(ROOT/'OFL.txt').read_text(encoding='utf8')
    # About credits just the five sample fonts, followed by the shared licence.
    about=about.replace('@@OFL_TERMS@@',ofl[ofl.index('This Font Software is licensed'):])
    bundle=font_bundle()
    faces=[]
    sections=[]
    choices=[]
    for i,(f,(script,code,lang)) in enumerate(FAMILIES.items()):
        encoded=base64.b64encode((OUT/(f+'.woff2')).read_bytes()).decode()
        about=about.replace('@@FONT:'+f+'@@',encoded)
        faces.append('@font-face{font-family:"'+f+'";src:url(data:font/woff2;base64,'+encoded+') format("woff2");font-weight:400;font-style:normal;font-display:swap}')
        label=descriptions.get(f,script)
        search=escape((label+' '+aliases.get(f,'')).strip())
        choices.append(f'<option value="{f}" data-code="{code}" data-search="{search}">{f}</option>')
        if code=='Qaaa':label='Kodava Lipi · project-private code'
        sections.append(f'''<article>
<div class="row"><h3><a class="fontDownload" href="fonts/{f}.ttf" download="{f}.ttf" aria-label="Download {f} (TTF)" title="Download {f}.ttf">{f}{download_icon}</a></h3><span class="tag" title="{label} display">{'Draft · ' if code in ('Tols','Qaaa') else ''}{code}</span></div>
<div class="print" lang="und-Brah" style="font-family: '{f}',serif">𑀓𑀺</div>
<div class="ctl cardActions"><button type="button" class="place" data-font="{f}" aria-label="Insert sample in {f}">+ Insert</button>
<button type="button" class="nativeCopy" data-font="{f}" aria-label="Copy {label} Unicode"{' disabled title="No standard text mapping in this draft"' if code=='Qaaa' else ''}>Copy Unicode</button></div>
</article>''')
    retained={f:''.join(sorted(c for c,v in project(f).items() if c==v)) for f in FAMILIES if f!='Brahmi'}
    fill={'DOWNLOAD_ICON':download_icon,'ZIP_SIZE':f'{bundle.stat().st_size/1_000_000:.1f} MB',
          'ITRANS':(HERE/'itrans.js').read_text(encoding='utf8'),
          'LATIN':(HERE/'latin.js').read_text(encoding='utf8'),
          'SCRIPT_FONTS':','.join('"'+name+'"' for name in FAMILIES),
          'UNICODE_MAPS':json.dumps(conversion_tables(),ensure_ascii=False,separators=(',',':')),
          'UNICODE_CODEC':(HERE/'unicode_codec.js').read_text(encoding='utf8'),
          'UNICODE_UI':(HERE/'unicode_view.js').read_text(encoding='utf8'),
          'RELATED':(HERE/'related.js').read_text(encoding='utf8'),
          'LATIN_CSS':(HERE/'latin.css').read_text(encoding='utf8'),
          'PICKER':(HERE/'font_picker.js').read_text(encoding='utf8'),
          'BOOKMARKS':(HERE/'bookmarks.js').read_text(encoding='utf8'),
          'EDITOR':(HERE/'editor.js').read_text(encoding='utf8'),
          'EDITOR_CSS':(HERE/'editor.css').read_text(encoding='utf8'),
          'PRESERVED':json.dumps(retained,ensure_ascii=False),'CHOICES':''.join(choices),'CARDS':'\n'.join(sections),
          'EXAMPLES':'\n'.join(f'<button type="button" data-value="{encode(t)}" aria-pressed="{str(i==0).lower()}">{s}</button>' for i,(s,t) in enumerate(examples)),
          'ENC':json.dumps(ENC,ensure_ascii=False),'CHILLU':json.dumps(CHILLU,ensure_ascii=False),
          'OFL':escape(ofl),'FACES':'\n'.join(faces)}
    for k,v in fill.items():
        assert raw.count('@@'+k+'@@')==1
        raw=raw.replace('@@'+k+'@@',v)
    assert '@@' not in raw and '@@' not in about
    # Publish the full app at the site root and keep the portable filename.
    # Both files work independently, including when the site uses a subpath.
    for name,page in [('index.html',raw),('Indic-Brahmi.html',raw),('about.html',about)]:
        content=page.encode('utf8')
        dest=ROOT/name
        dest.write_bytes(content)
        print(dest.name,len(content),'bytes')
if __name__=='__main__':main()
