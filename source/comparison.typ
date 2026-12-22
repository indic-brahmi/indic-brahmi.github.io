// typst compile --ignore-system-fonts --font-path fonts --ppi 130 source/comparison.typ Indic-Brahmi.png
#let ink = rgb("#113c36")
#let clay = rgb("#97421e")
#let grey = rgb("#465d56")
#let faint = rgb("#ccd3c9")
#set page(width: 920pt, height:auto, margin:(x:26pt,y:24pt), fill:rgb("#fbfaf4"))
#set text(font:"Libertinus Serif",size:13pt, fill:ink)
#set par(leading:1pt,spacing:2pt)
#let mono(t,color:grey,sz:10pt)=text(font:"DejaVu Sans Mono",size:sz,fill:color,t)
#let leftcol=("Brahmi","Malayalam-Brahmi","Grandhi-Brahmi","Tamil-Brahmi","Telugu-Brahmi","Nagari-Brahmi","Gurumukhi-Brahmi","Bengali-Brahmi","Assamese-Brahmi","Tigalari-Brahmi","Meitei-Brahmi","Ahom-Brahmi","Chakma-Brahmi","Sylheti-Brahmi","Lepcha-Brahmi","Limbu-Brahmi","Tibetan-Brahmi")
#let rightcol=("Saurashtra-Brahmi","Tirhuta-Brahmi","Kannada-Brahmi","Gujarati-Brahmi","Odia-Brahmi","Masaram-Gondi-Brahmi","Gunjala-Gondi-Brahmi","Warang-Citi-Brahmi","Ol-Chiki-Brahmi","Nag-Mundari-Brahmi","Ol-Onal-Brahmi","Tolong-Siki-Brahmi","Sora-Sompeng-Brahmi","Kodava-Brahmi","Wancho-Brahmi","Tangsa-Brahmi","Toto-Brahmi")
#let words=("𑀓𑀺","𑀮𑀺𑀧𑀺","𑀓𑀔𑀕𑀖")
#let cols=(153pt,47pt,80pt,136pt)
#let aligns=(left+horizon,center+horizon,center+horizon,center+horizon)
#grid(columns:(1fr,auto), align:(left+bottom,right+bottom),
  text(size:35pt)[Indic Brahmi],mono("ONE ENCODING  /  34 FONTS",sz:11pt))
#v(6pt)
#text(fill:grey,size:14pt)[Each column repeats the same Brahmi text. The font determines the shapes you see.]
#v(10pt)
#let panel(names)=block(width:100%)[
#line(length:100%,stroke:1pt+ink)
#grid(columns:cols,align:aligns,rows:25pt,mono("FONT FAMILY"),..("ki","lipi","ka kha ga gha").map(s=>text(size:14pt,style:"italic",fill:grey,s)))
#for (i,name) in names.enumerate(){
  let tone=if name in rightcol.slice(5) {clay}else{ink}
  let size=if name in ("Grandhi-Brahmi","Malayalam-Brahmi","Tigalari-Brahmi","Tibetan-Brahmi") {20pt}else{22pt}
  line(length:100%,stroke:0.5pt+faint)
  grid(columns:cols,align:aligns,rows:38pt,
   mono(name,color:tone,sz:10.4pt),
   ..words.map(w=>text(font:name,fill:ink,size:if w==words.last(){16pt}else{size},fallback:false,top-edge:"bounds",bottom-edge:"bounds",w)))
}
#line(length:100%,stroke:1pt+ink)]
#grid(columns:(416pt,416pt),column-gutter:36pt,panel(leftcol),panel(rightcol))
#v(8pt)
#grid(columns:(1fr,auto),align:(left+horizon,right+horizon),
 text(size:14pt,fill:clay)[The 12 new families are marked in rust.], text(size:13pt,fill:grey)[Unmatched letters keep their Brahmi forms. Tamil groups the four stops under one letter.])
