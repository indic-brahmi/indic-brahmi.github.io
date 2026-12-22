// The editable document is independent of the character sample and its font.
// A run holds the original string and a family name. DOM offsets and slices
// both use UTF-16. No transliteration or normalization occurs in this editor.
(() => {
  'use strict';
  const paper = byId('paper'), menu = byId('docFont'), message = byId('docStatus');
  const names = Array.from(family.options,o => o.value);
  const known = new Map(names.map(name => [name.toLowerCase(),name]));
  const defaultFont = names[0];
  // Capture the clean application before any pasted content or user edits.
  const shell = document.documentElement.cloneNode(true);
  // Keep links to site files usable after Save HTML moves a document off-site.
  if (/^https?:$/.test(location.protocol) && !byId('desktopZip')) {
    for (const link of shell.querySelectorAll('a.fontDownload, header nav a[href="about.html"]')) {
      link.href=new URL(link.getAttribute('href'),document.baseURI).href;
    }
  }
  const multiple = new Option('Mixed fonts','');
  multiple.disabled = true;
  menu.add(multiple);
  for (const name of names) menu.add(new Option(name,name));
  // Build the controls after taking the clean snapshot for Save HTML.
  installFontPicker(family);
  const syncPicker = installFontPicker(menu, () => select(cursor));

  function append(list,text,font) {
    if (!text) return;
    const tail = list[list.length-1];
    if (tail && tail.font === font) tail.text += text;
    else list.push({font,text});
  }
  function merge(...groups) {
    const list = [];
    for (const group of groups) for (const run of group) append(list,run.text,run.font);
    return list;
  }
  function plain(list) { return list.map(r => r.text).join(''); }
  function slice(list,start,end=Infinity) {
    const out = [];
    let from=0;
    for (const r of list) {
      const to=from+r.text.length;
      if (from>=end) break;
      if (to>start) append(out,r.text.slice(Math.max(0,start-from),end-from),r.font);
      from=to;
    }
    return out;
  }
  function formats(list) {
    if (!list.length) return null;
    return {'text/html': list.map(r => copyFormats(r.text,r.font)['text/html']).join(''),
            'text/plain':plain(list)};
  }
  const initial = JSON.parse(byId('docData').textContent);
  let runs = merge(initial.filter(r => r && names.includes(r.font) && typeof r.text === 'string'));
  let text=plain(runs), cursor=[text.length,text.length], pending=null;
  let composing=false, grouping=null;
  const back=[], forward=[];
  function status(s='') { message.textContent=s; message.hidden=!s; }
  function fontAt(i) {
    let end=0;
    for (const run of runs) {
      end+=run.text.length;
      if (end>i) return run.font;
    }
    return runs.length ? runs[runs.length-1].font : defaultFont;
  }
  function typingFont() {
    const [a,b]=cursor;
    return pending || fontAt(a===b && a ? a-1 : a);
  }
  function updateFont() {
    const [a,b]=cursor;
    menu.value=a!==b && slice(runs,a,b).length>1 ? '' : typingFont();
    syncPicker();
  }
  function refresh() {
    updateFont();
    const n=(text.match(/\S+/gu)||[]).length, f=new Set(runs.map(r=>r.font)).size;
    byId('docStats').textContent=n+(n===1?' word':' words')+' · '+f+(f===1?' font':' fonts');
    byId('undo').disabled=!back.length;
    byId('redo').disabled=!forward.length;
    byId('copyDoc').disabled=byId('copyDocUnicode').disabled=byId('saveDoc').disabled=!text;
  }

  // Save offsets, not live DOM ranges. The toolbar can take focus and the
  // editable spans can be split or joined without losing the selection.
  function offsets(range) {
    if (!range || !paper.contains(range.startContainer) || !paper.contains(range.endContainer)) return null;
    const part=document.createRange();
    part.selectNodeContents(paper);
    part.setEnd(range.startContainer,range.startOffset);
    const a=part.toString().length;
    part.setEnd(range.endContainer,range.endOffset);
    return [a,part.toString().length];
  }
  function remember() {
    if (composing || document.activeElement!==paper) return;
    const sel=document.getSelection();
    const p=sel && sel.rangeCount===1 && offsets(sel.getRangeAt(0));
    if (!p || p[0]===cursor[0] && p[1]===cursor[1]) return;
    cursor=p;
    pending=null;
    grouping=null;
    updateFont();
  }
  function point(index) {
    for (const span of paper.children) {
      const node=span.firstChild;
      if (!node) continue;
      if (index<=node.length) return [node,index];
      index-=node.length;
    }
    return [paper,paper.childNodes.length];
  }
  function select(p) {
    cursor=p;
    paper.focus({preventScroll:true});
    const range=document.createRange();
    range.setStart(...point(p[0]));
    range.setEnd(...point(p[1]));
    const selection=document.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    if (p[1]===text.length) paper.scrollTop=paper.scrollHeight;
    else if (range.getBoundingClientRect) {
      const caret=range.getBoundingClientRect(), rect=paper.getBoundingClientRect();
      if (caret.height && caret.bottom>rect.bottom) paper.scrollTop+=caret.bottom-rect.bottom+12;
      else if (caret.height && caret.top<rect.top) paper.scrollTop-=rect.top-caret.top+12;
    }
  }
  function render(focus=true) {
    const fragment=document.createDocumentFragment();
    for (const run of runs) {
      const span=document.createElement('span');
      span.style.fontFamily='"'+run.font+'", system-ui, sans-serif';
      span.textContent=run.text;
      fragment.append(span);
    }
    if (text.endsWith('\n')) {
      const br=document.createElement('br');
      br.dataset.tail='';
      fragment.append(br);
    }
    paper.replaceChildren(fragment);
    if (focus) select(cursor);
    refresh();
    status();
  }
  document.addEventListener('selectionchange',remember);
  for (const event of ['keyup','pointerup','focusout']) paper.addEventListener(event,remember);
  document.addEventListener('pointerdown',remember,true);

  function snapshot() { return {runs,cursor,pending}; }
  function change(next,position,font=null,kind='') {
    const now=Date.now();
    if (!kind || !grouping || grouping.kind!==kind || grouping.end!==cursor[0] ||
        cursor[0]!==cursor[1] || now-grouping.time>900) {
      back.push(snapshot());
      if (back.length>100) back.shift();
    }
    forward.length=0;
    grouping=kind ? {kind,time:now,end:position[1]} : null;
    runs=next;
    text=plain(runs);
    cursor=position;
    pending=font;
    render();
  }
  function history(from,to) {
    if (!from.length) return;
    remember();
    to.push(snapshot());
    ({runs,cursor,pending}=from.pop());
    text=plain(runs);
    grouping=null;
    render();
  }
  function replace(add,range=cursor,kind='') {
    const [a,b]=range;
    if (!add.length && a===b) return;
    const end=a+plain(add).length;
    const next=merge(slice(runs,0,a),add,slice(runs,b));
    change(next,[end,end],add.length ? add[add.length-1].font : typingFont(),kind);
  }
  byId('undo').addEventListener('click',()=>history(back,forward));
  byId('redo').addEventListener('click',()=>history(forward,back));
  menu.addEventListener('change',()=>{
    const font=menu.value, [a,b]=cursor;
    if (!names.includes(font)) return;
    if (a===b) {
      pending=font;
      grouping=null;
      select(cursor);
      updateFont();
    } else {
      change(merge(slice(runs,0,a),[{text:text.slice(a,b),font}],slice(runs,b)),cursor);
    }
  });
  function insertSamples(add) {
    if (!add.length || !plain(add)) return;
    const [a,b]=cursor;
    const space=[{font:add[0].font,text:' '}];
    const before=a && !/\s$/u.test(text.slice(0,a)) && !/^\s/u.test(plain(add));
    const after=b<text.length && !/^[\s.,!?।॥]/u.test(text.slice(b)) && !/\s$/u.test(plain(add));
    replace(merge(before?space:[],add,after?[{font:add[add.length-1].font,text:' '}]:[]));
    paper.scrollIntoView({block:'nearest'});
  }
  byId('insert').addEventListener('click',()=>insertSamples([{text:input.value,font:family.value}]));
  for (const button of document.querySelectorAll('button.place')) {
    button.addEventListener('click',()=>insertSamples([{text:input.value,font:button.dataset.font}]));
  }
  byId('example').addEventListener('click',()=>insertSamples([
    {text:'𑀫𑀮𑀬𑀸𑀴𑀁 ',font:'Malayalam-Brahmi'},
    {text:'𑀳𑀺𑀦𑁆𑀤𑀻 ',font:'Nagari-Brahmi'},
    {text:'𑀢𑀫𑀺𑀵𑁆 ',font:'Tamil-Brahmi'},
    {text:'𑀢𑁳𑀮𑀼𑀕𑀼',font:'Telugu-Brahmi'}
  ]));

  // Reconstruct plain strings and known fonts only. A template keeps pasted
  // markup inert. Styles, scripts, images and links never enter the editor.
  function collect(root,fallback) {
    const out=[];
    let recognized=false, boundary=false;
    function add(value,font) {
      if (!value) return;
      if (boundary && out.length && !out[out.length-1].text.endsWith('\n') && !value.startsWith('\n')) append(out,'\n',font);
      boundary=false;
      append(out,value,font);
    }
    function walk(n,parentFont) {
      if (n.nodeType===3) {
        if (boundary && /^\s*\n\s*$/u.test(n.data)) return;
        add(n.data,parentFont);
        return;
      }
      if (n.nodeType!==1 || /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|IFRAME|SVG|MATH|OBJECT|EMBED|HEAD|TITLE|META|LINK|BUTTON|TEXTAREA|SELECT)$/i.test(n.tagName)
          || n.hidden || n.style?.display==='none') return;
      if (n.tagName==='BR') {
        if (!n.hasAttribute('data-tail') && !n.classList.contains('Apple-interchange-newline')) add('\n',parentFont);
        return;
      }
      let font=parentFont;
      const fam=n.style?.fontFamily || n.getAttribute('face') || '';
      for (const choice of fam.split(',')) {
        const value=known.get(choice.trim().replace(/^['"]|['"]$/g,'').toLowerCase());
        if (value) { font=value; recognized=true; break; }
      }
      const block=/^(P|DIV|LI|SECTION|ARTICLE|HEADER|FOOTER|H[1-6]|BLOCKQUOTE|TR|PRE)$/.test(n.tagName);
      if (block && out.length) boundary=true;
      for (const child of n.childNodes) walk(child,font);
      if (block) boundary=true;
    }
    for (const child of root.childNodes) walk(child,fallback);
    return {out,recognized};
  }
  function readPaste(data) {
    const fallback=typingFont();
    const raw=data.getData('text/plain').replace(/\r\n?/g,'\n');
    const rich=data.getData('text/html');
    if (rich) {
      const template=document.createElement('template');
      template.innerHTML=rich;
      const {out,recognized}=collect(template.content,fallback);
      if (out.length && (recognized || !raw)) return out;
    }
    return raw ? [{text:expandSymbols(raw),font:fallback}] : [];
  }
  paper.addEventListener('paste',event=>{
    event.preventDefault();
    remember();
    if (!event.clipboardData) return;
    const add=readPaste(event.clipboardData);
    if (add.length) replace(add);
  });
  // Accept text from the clipboard only, without permitting arbitrary dropped markup.
  paper.addEventListener('drop',event=>event.preventDefault());
  documentSelection=range=>{
    const p=offsets(range);
    return p && p[0]!==p[1] ? formats(slice(runs,...p)) : null;
  };
  paper.addEventListener('cut',event=>{
    remember();
    if (cursor[0]!==cursor[1] && fillClipboard(event,formats(slice(runs,...cursor)))) replace([]);
  });
  byId('copyDoc').addEventListener('click',async ()=>{
    if (!text) return;
    const all=formats(runs);
    const ok=await writeFormats(all,()=>{
      const earlier=cursor;
      select([0,text.length]);
      const success=copyByEvent(all,false);
      if (success) select(earlier);
      return success;
    });
    status(ok ? 'Document copied with its fonts.' : 'The document is selected. Use Edit → Copy.');
  });
  byId('copyDocUnicode').addEventListener('click',async ()=>{
    if (!text) return;
    const selected=cursor[0]!==cursor[1];
    const parts=(selected ? slice(runs,...cursor) : runs).map(r=>scriptCodec.render(r.font,r.text));
    const ok=await copyUnicode(parts.map(p=>p.text).join(''));
    const retained=parts.some(p=>p.kept.size || p.unavailable);
    status(ok ? (selected ? 'Selection' : 'Document')+' copied as Unicode.'+
      (retained ? ' Unmapped text was kept as written.' : '') :
      'Unicode copy was blocked by the browser.');
  });

  // Keyboard input keeps the selected font separate from adjacent words.
  function typeText(value,[start,end],kind='') {
    // Only claim a prefix immediately before the insertion if it completes
    // a shortcut. Keep the surrounding runs intact and allow a single undo.
    if (value.includes(':')) {
      const prefix=text.slice(0,start).match(/:[a-z]*$/i)?.[0] || '';
      const expanded=expandSymbols(prefix+value);
      if (expanded!==prefix+value) {
        if (expanded.startsWith(prefix)) value=expanded.slice(prefix.length);
        else { start-=prefix.length; value=expanded; }
        kind='';
      }
    }
    replace(value ? [{font:typingFont(),text:value}] : [],[start,end],kind);
  }
  const segmenter=typeof Intl.Segmenter==='function' ? new Intl.Segmenter(undefined,{granularity:'grapheme'}) : null;
  function deleteTarget(forwardDelete) {
    const [a,b]=cursor;
    if (a!==b || (forwardDelete?b===text.length:a===0)) return cursor;
    if (segmenter) {
      const item=segmenter.segment(text).containing(forwardDelete?a:a-1);
      return [item.index,item.index+item.segment.length];
    }
    const length=forwardDelete ? Array.from(text.slice(a))[0].length : Array.from(text.slice(0,a)).pop().length;
    return forwardDelete ? [a,a+length] : [a-length,a];
  }
  paper.addEventListener('keydown',event=>{
    if (event.isComposing || composing || !(event.metaKey || event.ctrlKey) || event.altKey) return;
    const key=event.key.toLowerCase();
    if (key!=='z' && key!=='y') return;
    event.preventDefault();
    if (event.shiftKey || key==='y') history(forward,back);
    else history(back,forward);
  });
  paper.addEventListener('beforeinput',event=>{
    if (!event.cancelable || composing || event.isComposing || /Composition/.test(event.inputType)) return;
    remember();
    const type=event.inputType;
    const target=offsets(event.getTargetRanges?.()[0]);
    if (type==='historyUndo' || type==='historyRedo') {
      event.preventDefault();
      if (type==='historyUndo') history(back,forward); else history(forward,back);
    } else if (type==='insertParagraph' || type==='insertLineBreak') {
      event.preventDefault();
      replace([{font:typingFont(),text:'\n'}]);
    } else if ((type==='insertText' || type==='insertReplacementText') && event.data!=null) {
      event.preventDefault();
      if (event.data) typeText(event.data,target||cursor,'typing');
    } else if (type==='deleteContentBackward' || type==='deleteContentForward') {
      event.preventDefault();
      replace([],target && target[0]!==target[1] ? target : deleteTarget(type==='deleteContentForward'),type);
    } else if (type.startsWith('delete') && target && target[0]!==target[1]) {
      event.preventDefault();
      replace([],target);
    } else if (type.startsWith('format') || type==='insertFromPaste' || type==='insertFromDrop') {
      event.preventDefault();
    }
  });
  // Keep the native input method in charge of composing characters. After a
  // commit, replace just its changed substring and preserve adjacent runs.
  function reconcile() {
    if (composing) return;
    const value=plain(collect(paper,typingFont()).out);
    if (value===text) { render(); return; }
    let a=0, tail=0;
    while (a<text.length && text[a]===value[a]) ++a;
    while (a+tail<Math.min(text.length,value.length) && text[text.length-1-tail]===value[value.length-1-tail]) ++tail;
    if (/[\uDC00-\uDFFF]/.test(text.charAt(a))) --a;
    if (tail && /[\uDC00-\uDFFF]/.test(text.charAt(text.length-tail))) --tail;
    const insert=value.slice(a,value.length-tail);
    typeText(insert,[a,text.length-tail]);
  }
  paper.addEventListener('compositionstart',()=>{remember(); composing=true;});
  paper.addEventListener('compositionend',()=>{composing=false; reconcile();});
  paper.addEventListener('input',event=>{if (!event.isComposing) reconcile();});

  // A downloaded document contains all font data and a safe JSON snapshot
  // of the current runs. No clipboard HTML, local storage or server is needed.
  byId('saveDoc').addEventListener('click',()=>{
    if (!text) return;
    const state=shell.querySelector('#docData');
    state.textContent=JSON.stringify(runs).replaceAll('<','\\u003c').replaceAll('>','\\u003e').replaceAll('&','\\u0026');
    const file=new Blob(['<!doctype html>\n',shell.outerHTML],{type:'text/html;charset=utf-8'});
    const url=URL.createObjectURL(file);
    const link=document.createElement('a');
    link.href=url;
    link.download='Indic-Brahmi-Document.html';
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),60000);
    status('Open the downloaded HTML file to continue editing. Save again after making changes.');
  });
  render(false);
  if (text) byId('document').scrollIntoView({block:'start'});
})();

