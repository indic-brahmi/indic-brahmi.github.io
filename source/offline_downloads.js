// Only the separate portable edition includes this code. The website uses
// ordinary links to static files, with no download code or extra initial load.
(() => {
  'use strict';
  const payload=document.getElementById('desktopZip').textContent;
  const ranges=JSON.parse(document.getElementById('desktopRanges').textContent);
  const status=document.getElementById('fontDownloadStatus');
  function bytes(start,length) {
    const first=Math.floor(start/3);
    const end=Math.ceil((start+length)/3);
    const raw=atob(payload.slice(first*4,end*4));
    const skip=start%3;
    const result=new Uint8Array(length);
    for (let i=0;i<length;i++) result[i]=raw.charCodeAt(i+skip);
    return result;
  }
  function save(blob,name) {
    const url=URL.createObjectURL(blob);
    const link=document.createElement('a');
    link.href=url;
    link.download=name;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),60000);
  }
  for (const link of document.querySelectorAll('a.fontDownload')) {
    link.addEventListener('click',async event=>{
      event.preventDefault();
      status.hidden=true;
      try {
        if (link.id==='allFonts') {
          const padding=payload.endsWith('==')?2:payload.endsWith('=')?1:0;
          const archive=bytes(0,payload.length/4*3-padding);
          save(new Blob([archive],{type:'application/zip'}),link.download);
          return;
        }
        const [offset,length,expected]=ranges[link.download];
        const source=new Blob([bytes(offset,length)]).stream();
        const stream=source.pipeThrough(new DecompressionStream('deflate-raw'));
        const data=await new Response(stream).arrayBuffer();
        if (data.byteLength!==expected) throw Error('Incomplete font');
        save(new Blob([data],{type:'font/ttf'}),link.download);
      } catch {
        status.textContent=link.id==='allFonts' ? 'Could not save the font archive.' :
          'This browser could not extract the font. Choose Download all fonts and unzip the archive.';
        status.hidden=false;
      }
    });
  }
})();
