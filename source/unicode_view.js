// These buttons intentionally offer plain text only. Rich copy and keyboard
// shortcuts on the Brahmi preview still carry the original text and font.
async function copyUnicode(text) {
  if (!text) return false;
  if (navigator.clipboard?.writeText) {
    try { await navigator.clipboard.writeText(text); return true; } catch {}
  }
  const formats={'text/plain':text};
  return writeFormats(formats,()=>{
    const previous=document.activeElement, field=document.createElement('textarea');
    field.readOnly=true;
    field.value=text;
    field.style.cssText='position:fixed;top:0;left:-10000px';
    document.body.append(field);
    try {
      field.focus({preventScroll:true});
      field.select();
      return copyByEvent(formats,false);
    } finally {
      field.remove();
      previous?.focus({preventScroll:true});
    }
  });
}

const unicodeView=(()=>{
  const field=byId('latin'), copy=byId('copyNative');
  let source=null, last=null, bounds=null;

  function describe(result) {
    const notes=[];
    if (result.kept.size) {
      const codes=[...result.kept].slice(0,6).map(hex).join(' · ');
      notes.push('Unmapped characters kept unchanged ('+codes+').');
    }
    if (result.shared.size) {
      const letters=[...result.shared].slice(0,5).join(' ');
      notes.push(letters+' can represent several Brahmi letters. New input uses the first matching letter.');
    }
    notice('latinNote',notes.join(' '));
  }
  function display(text) {
    // Restore a pasted spelling verbatim when returning from another input
    // mode. Only generated examples should follow a change of display font.
    bounds=null;
    const saved=source && source.brahmi===text;
    const result=saved ? source.result : scriptCodec.render(family.value,text);
    const value=saved ? source.original : result.text;
    if (field.value!==value) field.value=value;
    last=result.units;
    describe(result);
  }
  function read() {
    const result=scriptCodec.parseUnicode(field.value,last,bounds);
    bounds=null;
    last=result.units;
    source={original:field.value,brahmi:result.text,result};
    describe(result);
    return result.text;
  }
  // The selection disambiguates edits of repeated identical glyphs.
  field.addEventListener('beforeinput',event=>{
    if (event.isComposing || !field.hasAttribute('data-unicode')) return;
    let left=field.selectionStart, right=field.value.length-field.selectionEnd;
    if (field.selectionStart===field.selectionEnd) {
      if (event.inputType==='deleteContentBackward') --left;
      if (event.inputType==='deleteContentForward') --right;
    }
    bounds={left,right};
  });
  field.addEventListener('compositionstart',()=>{bounds=null;});

  function update() {
    const font=family.value, name=scriptCodec.profiles[font]?.name || 'Brahmi';
    const unavailable=font!=='Brahmi' && !scriptCodec.profiles[font];
    copy.disabled=unavailable || !input.value;
    copy.title=unavailable ? 'No Unicode mapping for this draft' : 'Copy the preview as plain '+name+' text';
    notice('nativeStatus',unavailable ?
      'Kodava Lipi uses private drawing slots in this draft. Use Copy Brahmi to keep its font.' : '');
  }
  copy.addEventListener('click',async ()=>{
    if (copy.disabled) return;
    // Always convert the current preview. The input may be Latin, another
    // Unicode script, or an earlier spelling of an ambiguous character.
    const font=family.value, text=input.value;
    const result=scriptCodec.render(font,text);
    if (result.unavailable || !text) return;
    const ok=await copyUnicode(result.text);
    if (font!==family.value || text!==input.value) return;
    const name=scriptCodec.profiles[font]?.name || 'Brahmi';
    if (ok) {
      const detail=result.kept.size ? ' Unmapped letters remain in Brahmi.' :
        result.shared.size ? ' Some Brahmi letters share the same spelling.' : '';
      notice('nativeStatus','Copied as '+name+' Unicode.'+detail);
    } else {
      // Allow manual copying without overwriting the user's input or preview.
      notice('nativeStatus','Use Edit → Copy to copy the selected Unicode text.\n');
      const node=document.createTextNode(result.text);
      byId('nativeStatus').append(node);
      const selection=document.getSelection(), range=document.createRange();
      range.selectNodeContents(node);
      selection.removeAllRanges();
      selection.addRange(range);
    }
  });
  function installCards() {
    for (const button of document.querySelectorAll('.nativeCopy')) {
      const name=button.dataset.font;
      if (button.disabled) continue;
      let timer;
      button.addEventListener('click',async ()=>{
        const result=scriptCodec.render(name,input.value);
        const ok=await copyUnicode(result.text);
        clearTimeout(timer);
        button.textContent=!input.value ? 'No text' : !ok ? 'Copy blocked' :
          result.kept.size ? 'Copied · includes Brahmi' : 'Copied';
        timer=setTimeout(()=>{button.textContent='Copy Unicode';},2300);
      });
    }
  }
  return {update,display,read,installCards};
})();
