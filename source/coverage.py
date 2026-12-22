"""Build the India coverage register from the bundled snapshots. Python 3.12."""
import json,csv,re,base64,hashlib
from pathlib import Path
from collections import defaultdict,Counter
from html import escape
from fontTools.ttLib import TTFont
import unicodedata as ud
from profiles import ROOT,HERE,FAMILIES,source,OUT
D=ROOT/'research'
snap=json.loads((D/'snapshot.json').read_text())
S=dict(s.split(' ',1) for s in '''Ahom Ahom
Arab Arabic
Armn Armenian
Beng Bengali–Assamese
Bhks Bhaiksuki
Brah Brahmi
Brai Braille
Cakm Chakma
Chis Chisoi
Cyrl Cyrillic
Deva Devanagari
Diak Dives Akuru
Dogr Dogra
Dsrt Deseret
Dupl Duployan
Gong Gunjala Gondi
Gonm Masaram Gondi
Gran Grantha
Gujr Gujarati
Gukh Gurung Khema
Guru Gurmukhi
Hebr Hebrew
Kawi Kawi
Khar Kharoshthi
Khmr Khmer
Khoj Khojki
Knda Kannada
Krai Kirat Rai
Kthi Kaithi
Latn Latin
Lepc Lepcha
Limb Limbu
Lisu Lisu
Mahj Mahajani
Marc Marchen
Mlym Malayalam
Modi Modi
Mong Mongolian
Mroo Mro
Mtei Meetei Mayek
Mult Multani
Mymr Myanmar
Nagm Nag Mundari
Nand Nandinagari
Newa Newa
Olck Ol Chiki
Onao Ol Onal
Orya Odia
Pauc Pau Cin Hau
Phag Phags-pa
Ranj Ranjana
Saur Saurashtra
Sgnw SignWriting
Shaw Shavian
Shrd Sharada
Sidd Siddham
Sind Khudawadi
Sinh Sinhala
Sora Sora Sompeng
Soyo Soyombo
Sylo Syloti Nagri
Syrc Syriac
Takr Takri
Taml Tamil
Telu Telugu
Thaa Thaana
Thai Thai
Tibt Tibetan
Tirh Tirhuta
Tnsa Tangsa
Tols Tolong Siki
Toto Toto
Tutg Tulu-Tigalari
Wara Warang Citi
Wcho Wancho
Zxxx Unwritten
Zyyy Common / unspecified
Zzzz Unknown'''.splitlines())
S['Qaaa']='Kodava Lipi (project code)'
NO={'Zxxx','Zyyy','Zzzz'}
families=defaultdict(list)
for f,(_,code,_) in FAMILIES.items():families[code].append(f)
extra={'Gong':'GunjalaGondi','Gonm':'MasaramGondi','Lisu':'Lisu','Nagm':'NagMundari','Olck':'OlChiki',
'Pauc':'PauCinHau','Sora':'SoraSompeng','Wcho':'Wancho','Wara':'WarangCiti','Takr':'Takri','Kthi':'Kaithi','Shrd':'Sharada',
'Modi':'Modi','Newa':'Newa','Khoj':'Khojki','Sind':'Khudawadi','Mroo':'Mro','Mult':'Multani','Mahj':'Mahajani','Sidd':'Siddham'}
extra={sc:x for sc,x in extra.items() if sc not in families}
spans={'Gong':0x11d60,'Gonm':0x11d00,'Lisu':0xa4d0,'Nagm':0x1e4d0,'Olck':0x1c50,'Pauc':0x11ac0,'Sora':0x110d0,
 'Wcho':0x1e2c0,'Wara':0x118a0,'Takr':0x11680,'Kthi':0x11080,'Shrd':0x11180,'Modi':0x11600,'Newa':0x11400,
 'Khoj':0x11200,'Sind':0x112b0,'Mroo':0x16a40,'Mult':0x11280,'Mahj':0x11150,'Sidd':0x11580}
# A few significant candidates need finer distinctions than either source offers.
# Focus is an editorial research queue, not a count of Indian languages or a ranking by size.
focus={
'mni':('Mtei','Meitei / Meetei. Review final lonsum letters and modern versus historical spelling.'),
'aho':('Ahom','Tai Ahom. Heritage and revival use. Native-speaker vitality and script use are separate questions.'),
'ccp':('Cakm','Census mother tongue under Bengali. Check the inherent vowel and final signs with Chakma readers.'),
'syl':('Sylo','Sylheti / Siloti. Compare Syloti Nagri with current writing practices in the Barak Valley.'),
'lep':('Lepc','Róng. Check final signs and medial consonants. The display currently covers a subset of clusters.'),
'lif':('Limb','Yakthung / Sirijonga. Review long vowels, final signs and medial combinations.'),
'lbj':('Tibt','Ladakhi. Test local spelling and stacking conventions with Ladakhi readers.'),
'bod':('Tibt','Tibetan. Check native orthography separately from Sanskrit-style transliteration.'),
'saz':('Saur','Census mother tongue under Gujarati. Check the Saurashtra script with community readers.'),
'mai':('Tirh','Maithili. Tirhuta / Mithilakshar merits its own review alongside Devanagari.'),
'kfa':('Qaaa','Kodava Lipi draft. Check vowel signs and the angular letterforms with Kodava readers. Qaaa is a private project label.'),
'sat':('Olck','Santali / Santhali. A scheduled language. Check the Ol Chiki alphabet in its own right.'),
'hoc':('Wara','Ho. Review the Warang Citi alphabet, case distinctions and native word breaks.'),
'kru':('Tols','Kurukh / Oraon / Kurux. Evaluate Tolong Siki and document local alternatives.'),
'unr':('Nagm Onao','Mundari Bani / Nag Mundari for Mundari. Ol Onal for Bhumij. The sources share a code here. Keep separate community reviews.'),
'srb':('Sora','Sora / Saora / Savara. Review Sora Sompeng. Verify which census returns correspond to Sora.'),
'gon':('Gonm Gong','Gondi is a macrolanguage. Check Masaram Gondi and Gunjala Gondi separately for each variety.'),
'wsg':('Gong Gonm','Adilabad Gondi. Validate each script with local readers.'),
'esg':('Gonm','Aheri Gondi. Check regional script preference.'),
'gno':('','Northern Gondi. The macro record has several scripts. Establish the local choice independently.'),
'nst':('Tnsa','Tangsa / Tangshang. Review local varieties and the treatment of tone.'),
'nnp':('Wcho','Wancho. Review tone marks and native punctuation.'),
'txo':('Toto','Toto. Seek contemporary school or community texts and confirm the preferred spelling.'),
'kyw':('Chis','Kudmali / Kurmali. Investigate Chisoi separately from regional scripts.'),
'kht':('Mymr','Tai Khamti. Verify Khamti-specific letters and forms in Myanmar script.'),
'aio':('Mymr','Tai Aiton. Review local Myanmar-script forms independently.'),
'phk':('Mymr','Tai Phake. Verify Phake-specific forms, tones and use in Assam.'),
'ksu':('Mymr','Tai Khamyang. Confirm present-day reading and teaching practices.'),
'trp':('','Kokborok / Kok Borok. Census label Kokbarak under Tripuri. Evaluate Bengali and Roman orthographies separately.'),
'kxu':('','Kui. Check Odia-based spelling and local extensions.'),
'bhb':('','Bhili. Identify the variety and local spelling before choosing between scripts.'),
'kha':('','Khasi. Review the Latin orthography, including its diacritics.'),
'grt':('','Garo / A·chik. Check the distinct spelling of the glottal stop.'),
'lus':('','Mizo / Lushai. Review diacritics and tone conventions in Latin script.'),
'kfq':('','Korku. Verify spelling conventions in Devanagari.'),
'bho':('','Bhojpuri. Census mother tongue under Hindi. Separate contemporary Devanagari use from the Kaithi tradition.'),
'awa':('','Awadhi. Census mother tongue under Hindi. Review present-day use of the listed scripts.'),
'mag':('','Magahi. Census mother tongue under Hindi. Separate current and heritage uses.'),
'raj':('','Rajasthani. Census mother tongue under Hindi. Check individual varieties before choosing sample texts.'),
'adi':('','Adi. Document Latin orthography and investigate community interest in Tani Lipi.'),
'mrg':('','Mising / Mishing. Investigate local spelling and Tani-script work separately.'),
'brx':('','Bodo / Boro. A scheduled language. Check language-specific use of Devanagari.'),
'kas':('','Kashmiri. Evaluate Arabic-derived writing and Devanagari separately. Track Sharada as a separate tradition.'),
'snd':('','Sindhi. Separate Arabic-derived, Devanagari and historical writing.'),
'kok':('','Konkani. Cross-check the macrolanguage against regional varieties and community script preferences.'),
}
def gather():
    merged={r['iso'] or r['glotto']:dict(r) for r in snap['glottolog']}
    tags=defaultdict(list)
    for iso,name,script,tag,region in snap['langtags']:
        if iso not in merged:merged[iso]=dict(iso=iso,name=name,glotto='',family='',category='Tag only',aes='')
        tags[iso].append((name,script,tag,region))
    for key,r in merged.items():
        tt=tags[key]
        scripts=sorted({i[1] for i in tt}-NO)
        if key=='kfa':scripts.append('Qaaa')
        notes=sorted({i[1] for i in tt}&NO)
        names=sorted({i[0] for i in tt}-{r['name']})
        priority,review=focus.get(key,('',''))
        pr=priority.split()
        assert set(pr)<=set(scripts),(key,pr,scripts)
        f=[f for sc in scripts for f in families.get(sc,[]) if sc!='Beng' or
            (key=='asm' and f=='Assamese-Brahmi') or (key!='asm' and f=='Bengali-Brahmi')]
        gaps=[sc for sc in scripts if sc not in families]
        status=('No script identified' if not scripts else ('No matching view' if not f else
             'Partial script match' if gaps else 'All listed scripts matched'))
        if r['category']=='Spoken L1 Language' and r['aes'] and r['aes']!='extinct':group='Spoken L1'
        elif not r['glotto']:group='Tag only'
        elif r['category']=='Sign Language':group='Signed'
        elif r['aes']=='extinct':group='Historical or dormant'
        else:group='Other records'
        if r['category']=='Unattested':
            review='Unattested record. Do not infer present-day writing from a catalogue tag.'
        r.update(key=key,aliases=' · '.join(names),scope=group,codes=scripts,flags=notes,priority=pr,note=review,
           tag=' · '.join(sorted(i[2] for i in tt)),fonts=f,gaps=gaps,match=status,
           related=[],region='India primary' if any(i[3]=='primary' for i in tt) else 'India additional' if tt else '')
    return merged
# Census entries group varieties and sometimes cut across the ISO taxonomy.
# These codes are navigation hints only. Never move a population to an ISO record.
A='asm ben brx doi,dgo guj hin kan kas kok,gom mai mal mni mar nep ori,ory pan san sat snd tam tel urd'.split()
B='''adi pus anm njm njo - bft bhb - unr
bpy - nri nbc kfa der dis eng gbj,gau,gdb gnb
grt gon,gno,wsg,esg hlb rnl hmr hoc kxv jun nbu mjw,ajz
khn khr kha,pbv nkh kix kxv kfk xis kdq cdz
kfb,nit kmm kfc nbe kfq kfp kff kxu - kru
lbj lae lah mrh lax lep njn lif njh lus
mjt,kmj nbi nma nng mrg mxj,clk,mhu rmz twm,kkf unx unr
caq,ncb,nik njz,apt njb pck pci - nph npo rah -
nnl,nre nsa srb,svr nsm xsr scl taj nmf nst tcz
bod,prx trp,ria tcy vap nnp yim - nzm zom'''.split()
redirect={'Chakma':'ccp','Saurashtra/Saurashtri':'saz','Bhojpuri':'bho','Awadhi':'awa','Magadhi/Magahi':'mag',
          'Kokbarak':'trp','Kodava':'kfa','Kumauni':'kfy','Brajbhasha':'bra','Rajasthani':'raj','Rongmei':'nbu',
          'Gondi':'gon','Garo':'grt','Kangri':'xnr','Apatani':'apt','Tulu':'tcy','Kurmali Thar':'kyw',
          'Konkani':'kok','Pnar/Synteng':'pbv','Bundeli/Bundel khandi':'bns','Khasi':'kha','Purkhi':'prx',
          'Lamani/Lambadi/Labani':'lmn','Reang':'ria','Bhilali':'bhi','Haryanvi':'bgc','Garhwali':'gbm',
          'Badaga':'bfq','Surgujia':'sgj','Marwari':'mwr','Mandeali':'mjl',
          'Chhattisgarhi':'hne','Malvi':'mup','Bhadrawahi':'bhd','Sadan/Sadri':'sck','Sirmauri':'srx','Panch Pargania':'tdb'}
# Skip disputed matches. Retain the independent reported mother tongue.

def census(records):
    assert len(A)==22 and len(B)==99
    groups={}; children=[]
    with (D/'census-source.csv').open(encoding='utf-8',newline='') as f:
      for q in csv.DictReader(f):
        a=q['part'];n=int(q['no']);key=a+str(n)
        candidates=(A if a=='A' else B)[n-1]
        ids=[] if candidates=='-' else candidates.split(',')
        assert all(id in records for id in ids), (key,ids)
        group=groups.setdefault(key,dict(part=a,no=n,id=key,name=q['group'],count=int(q['group_total']),ids=ids,other=0,mt=[]))
        if q['return'].casefold()=='others':
            group['other']+=int(q['persons']);continue
        match=redirect.get(q['return'])
        if not match and len(ids)==1 and q['return'].casefold()==group['name'].casefold():match=ids[0]
        if match:assert match in records,match
        group['mt'].append([q['return'],int(q['persons'])])
        children.append(dict(name=q['return'],parent=group['name'],id=key,part=a,count=int(q['persons']),link=match or ''))
        if match and q['return'].lower()!=group['name'].lower():records[match]['related'].append(q['return']+' under '+group['name'])
    for g in groups.values():
        assert sum(x[1] for x in g['mt'])+g['other']==g['count'],g['name']
        for iso in g['ids']:records[iso]['related'].append(g['id']+' '+g['name'])
        codes={c for i in g['ids'] for c in records[i]['codes']}
        if g['name']=='Bhumij':codes={'Onao'}
        if g['name']=='Mundari':codes.discard('Onao')
        g['scripts']=sorted(codes)
    assert len(groups)==121 and len(children)==270
    assert sum(g['count'] for g in groups.values())==1208979435
    return list(groups.values()),children
def field(vals):return ' | '.join(vals)
def names(codes):return field(S[x] for x in codes)
def savecsv(path,header,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(header)
        for row in rows:
            assert len(header)==len(row)
            assert all(not str(c).startswith(('=','@','+','-')) for c in row),row
            writer.writerow(row)
def pack_fonts():
    native={}
    css=[];credits=[]
    for sc,fs in families.items():
        f=fs[0]
        original=source(f)
        # A common string shows comparisons. It remains Brahmi when copied.
        native[sc]='𑀓𑀺'
        path=OUT/(f+'.woff2')
        css.append(fontcss(sc,path))
        assert all(ord(i) in TTFont(path).getBestCmap() for i in native[sc])
    for sc,name in extra.items():
        path,=(D/'native').glob('NotoSans'+name+'-Regular.*tf')
        tt=TTFont(path)
        assert 'Open Font License' in tt['name'].getDebugName(13)
        credits.append(tt['name'].getDebugName(1)+'\n'+tt['name'].getDebugName(0))
        native[sc]=' '.join([chr(i) for i in sorted(tt.getBestCmap()) if spans[sc]<=i<spans[sc]+128
                    and ud.category(chr(i)).startswith('L')][:5])
        assert len(native[sc].split())==5
        css.append(fontcss(sc,path))
    assert len(native)==46
    return native,'\n'.join(css),'\n\n'.join(credits)
def fontcss(sc,path):
    ext=path.suffix[1:]
    fmt={'ttf':'truetype','otf':'opentype','woff2':'woff2'}[ext]
    return '@font-face{font-family:"index-'+sc+'";src:url(data:font/'+ext+';base64,'+base64.b64encode(path.read_bytes()).decode()+') format("'+fmt+'");font-display:swap}'
def ciil(records):
    material=json.loads((D/'ciil.json').read_text())
    at_risk=material['sppel']
    assert len(at_risk)==117 and len(material['archive'])==76
    primers=material['primers']
    assert len(primers)==127 and len(set(p['g'] for p in primers))==116
    assert sum(row['st']=='Listed as released' for row in primers)==119
    for t in primers:
        if t['isbn']:
            digits=t['isbn'].replace('-','')
            assert len(digits)==13 and sum((1 if i%2==0 else 3)*int(x) for i,x in enumerate(digits))%10==0
    # The names in the three annexes are retained separately, even when related.
    # A related catalogue entry never implies an identity or the current use of a script.
    leads="""- - - oon caq - - sii - bhu
       - biy gbj bfw dhi gaq pcj hoy mha mro
       pcj - - txo aim aot - biu bang1369 bgr
       zyp cdf nct dln - gvr - - kbg ksu
       kht nkd - - lmk lis mrh zkr nmo -
       - new new phk suv pub ral rnl sdp -
       sgp tang1377 tro - - lis zkr cih drd bfu
       jda - jna xns rnp spt - btv - -
       - - - - - - - - - -
       - - - era - xuj kej - - ima
       ymr - mjv - udg muv pcf - - sle
       tcx url - - - div nll""".split()
    assert len(leads)==117
    for row,key in zip(at_risk,leads,strict=True):
        if key=='-':key=''
        rec=records.get(key,{})
        if key:assert rec and (rec['iso']==key or rec['glotto']==key)
        row.update(key=key,record=rec.get('name',''),codes=rec.get('codes',[]),fonts=rec.get('fonts',[]))
        if key:rec['related'].append('SPPEL '+str(row['n'])+' '+row['name'])
    savecsv(ROOT/'India-SPPEL.csv',['SPPEL no','Name in programme','Zone','Possible related record','Related ISO code or Glottocode','Script leads to verify','Brahmi display candidates'],
        [[r['n'],r['name'],r['area'],r['record'],r['key'],names(r['codes']),field(r['fonts'])] for r in at_risk])
    savecsv(D/'CIIL-Archive.csv',['Bhasha Sanchika no','Name'],[[t['n'],t['name']] for t in material['archive']])
    savecsv(D/'CIIL-Primers.csv',['Entry','Language group no','Name','Edition or language label','ISBN-13','Status in November 2025'],
          [[t['n'],t['g'],t['name'],t['variant'],t['isbn'],t['st']] for t in primers])
    print('SPPEL rows, identifier leads, script leads',len(at_risk),sum(bool(x['key']) for x in at_risk),sum(bool(x['codes']) for x in at_risk))
    return material
def main():
    data=gather()
    gs,ms=census(data)
    material=ciil(data)
    R=sorted(data.values(),key=lambda r:r['name'].casefold())
    assert len(R)==557 and len([t for t in R if t['scope']=='Spoken L1'])==452
    assert data['tcy']['codes']==['Tutg'] and data['tcy']['fonts']==['Tigalari-Brahmi']
    assert next(t for t in gs if t['name']=='Tulu')['scripts']==['Tutg']
    assert set(S)-{"Qaaa"}==set(i[2] for i in snap['langtags'])
    native,css,credits=pack_fonts()
    scripts=[]
    for sc in sorted(set(S)-NO,key=lambda code:S[code]):
        ids=[r['key'] for r in R if sc in r['codes']]
        scripts.append(dict(sc=sc,name=S[sc],ids=ids,langs=[data[i]['name'] if sc!='Onao' else 'Bhumij (shared code unr)' for i in ids],
                           fonts=families.get(sc,[]),status='Brahmi view' if sc in families else 'Native sample' if sc in extra else 'Catalogue only',
                           sample=native.get(sc,'')))
    assert len(scripts)==76 and sum(t['status']=='Brahmi view' for t in scripts)==33
    savecsv(ROOT/'India-Languages.csv',
        ['Language record','Other names','ISO 639-3','Glottocode','Family or Glottolog grouping','Record set','Glottolog category',
         'Glottolog AES (global)','Project script focus','Candidate scripts','Script codes','Unspecified tag flags',
         'Brahmi display candidates','Script match only','Other scripts to review','Related Census and SPPEL labels (navigation only)',
         'Review note','Source tags (filtered)','India in LangTags','Glottolog URL'],
        [[r['name'],r['aliases'],r['iso'],r['glotto'],r['family'],r['scope'],r['category'],r['aes'],
          names(r['priority']),names(r['codes']),field(r['codes']),names(r['flags']),field(r['fonts']),r['match'],names(r['gaps']),
          field(r['related']),r['note'],r['tag'],r['region'],'https://glottolog.org/resource/languoid/id/'+r['glotto'] if r['glotto'] else ''] for r in R])
    header=['Census ID','2011 Census group','Schedule in 2011','Persons','Named mother tongues','Other returns','Related ISO entries to investigate','Script leads only']
    grouprows=[[g['id'],g['name'],'Scheduled' if g['part']=='A' else 'Non-scheduled',g['count'],field(m[0] for m in g['mt']),
                g['other'],field(g['ids']),names(g['scripts'])] for g in gs]
    savecsv(D/'Census-Groups.csv',header,grouprows)
    savecsv(ROOT/'India-Non-Scheduled.csv',header,grouprows[22:])
    savecsv(D/'Census-Mother-Tongues.csv',['Reported mother tongue','Group','Group ID','Persons','ISO lead only'],
            [[t['name'],t['parent'],t['id'],t['count'],t['link']] for t in ms])
    savecsv(D/'Scripts.csv',['Script','Code','Project status','Project views','Related catalogue records','Record IDs'],
        [[t['name'],t['sc'],t['status'],field(t['fonts']),field(t['langs']),field(t['ids'])] for t in scripts])
    savecsv(D/'Review.csv',['Language record','Key','Script focus','Reader review needed','Glottocode','Related Census and SPPEL labels'],
            [[data[k]['name'],k,names(data[k]['priority']),note,data[k]['glotto'],field(data[k]['related'])] for k,(_,note) in focus.items()])
    savecsv(D/'Script-links.csv',['ISO 639-3','Language tag name','Code','Script','Language tag','India in LangTags'],
            [[i,n,c,S[c],t,r] for i,n,c,t,r in snap['langtags']])
    bundle=dict(ciil=material,records=R,groups=gs,returns=ms,scripts=scripts,names=S,focus=list(focus))
    facts=Counter(t['scope'] for t in R)
    facts.update({'group names':len(gs),'named mother tongues':len(ms),'script codes':len(scripts),'priority':len(focus),
       'linked groups':sum(bool(g['scripts']) for g in gs),'living records with a tag for a specific script':sum(r['scope']=='Spoken L1' and bool(r['codes']) for r in R),
       'living AES 2 to 5':sum(r['scope']=='Spoken L1' and r['aes']!='not endangered' for r in R),
       'distinct code/script links':len({(i,c) for i,n,c,t,r in snap['langtags'] if c not in NO})})
    print(dict(facts))
    if (HERE/'directory.html.in').exists():
        content=(HERE/'directory.html.in').read_text(encoding='utf8')
        for key,val in [('DATA',json.dumps(bundle,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')),
            ('CSS',css),('OFL',escape(credits+'\n\n'+(ROOT/'OFL.txt').read_text())),('MIT',escape((D/'SIL-LangTags-LICENSE.txt').read_text()))]:
            assert content.count('@@'+key+'@@')==1
            content=content.replace('@@'+key+'@@',val)
        (ROOT/'India-Languages.html').write_text(content,encoding='utf8')
if __name__=='__main__':main()
