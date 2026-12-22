// Verify regular relative download links and, if supplied, the one-file export.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {JSDOM}=require('jsdom');
const root=path.join(__dirname,'..');
const read=file=>fs.readFileSync(path.join(root,file));
const names=Object.keys(JSON.parse(read('families.json')));
const bundle='Indic-Brahmi-Fonts.zip';
const page=read('index.html').toString();

function checkLinks(doc,base) {
  const links=[...doc.querySelectorAll('#grid article h3 > a[download]')];
  assert.equal(links.length,34);
  assert.deepEqual(links.map(link=>link.textContent.trim()),names);
  for (const [index,link] of links.entries()) {
    const file=names[index]+'.ttf';
    assert.equal(link.download,file);
    assert.equal(link.href,new URL('fonts/'+file,base).href);
    assert.equal(link.closest('article').querySelector('.place').dataset.font,names[index]);
    assert(read('fonts/'+file).length>0);
  }
  const all=doc.querySelector('#compare a[download]');
  assert(all.textContent.includes('Download all fonts'));
  assert.equal(all.href,new URL(bundle,base).href);
  assert.equal(all.download,bundle);
  assert(all.textContent.includes((read(bundle).length/1e6).toFixed(1)+' MB'));
  return [...links,all];
}
for (const url of ['https://indic-brahmi.github.io/','https://example.github.io/indic-brahmi/']) {
  const {window}=new JSDOM(page.slice(page.indexOf('<main>'),page.indexOf('</main>')+7),{url});
  checkLinks(window.document,url);
  window.close();
}
assert(!page.includes('id="desktopZip"'));
console.log('Website downloads passed. All 34 individual TTF links and the ZIP point to the expected files at the site root and on a project subpath.');

async function offline(file) {
  const source=fs.readFileSync(file,'utf8');
  const url='file:///offline/Indic-Brahmi.html';
  const payload=source.match(/<script id="desktopZip"[^>]*>([^<]+)<\/script>/)[1];
  const {window:w}=new JSDOM(source.replace(payload,''),{url,runScripts:'outside-only'});
  const doc=w.document;
  const about=doc.querySelector('header nav a[href="about.html"]');
  assert.equal(about.href,'file:///offline/about.html');
  const companion=fs.readFileSync(path.join(path.dirname(file),'about.html'),'utf8');
  assert.equal(companion.replaceAll('href="Indic-Brahmi.html','href="index.html'),read('about.html').toString());
  doc.getElementById('desktopZip').textContent=payload;
  const links=checkLinks(doc,url);
  const status=doc.getElementById('fontDownloadStatus');
  Object.assign(w,{Blob,Response,DecompressionStream,atob});
  let complete,lastBlob;
  w.URL.createObjectURL=blob=>{lastBlob=blob;return 'blob:download';};
  w.URL.revokeObjectURL=()=>{};
  const nativeClick=w.HTMLAnchorElement.prototype.click;
  w.HTMLAnchorElement.prototype.click=function() {
    if (this.href==='blob:download') complete({file:this.download,blob:lastBlob});
    else nativeClick.call(this);
  };
  w.eval(doc.getElementById('offlineDownloads').textContent);
  async function download(link) {
    return new Promise((resolve,reject)=>{
      const timeout=setTimeout(()=>reject(Error('Download failed for '+link.download+': '+status.textContent)),5000);
      complete=value=>{clearTimeout(timeout);resolve(value);};
      link.click();
    });
  }
  try {
    for (const link of links) {
      const result=await download(link);
      assert.equal(result.file,link.download);
      assert.equal(result.blob.type,link.download===bundle?'application/zip':'font/ttf');
      assert(Buffer.from(await result.blob.arrayBuffer()).equals(read(link.getAttribute('href'))),result.file);
      assert(status.hidden);
    }
    // ZIP download also works without the optional browser decompression API.
    w.DecompressionStream=undefined;
    links[0].click();
    assert(!status.hidden && status.textContent.includes('Download all fonts'));
    assert.equal((await download(links.at(-1))).file,bundle);
    assert(status.hidden);
    console.log('Portable downloads passed. All 34 font blobs and the ZIP matched the original bytes. The ZIP fallback works without individual font extraction.');
  } finally { w.close(); }
}
if (process.argv[2]) offline(process.argv[2]).catch(error=>{console.error(error);process.exitCode=1;});
