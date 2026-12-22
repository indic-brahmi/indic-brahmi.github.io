// A bookmark stores the display font and input method, never the user's text.
(() => {
  const methods={iso:'ISO',itrans:'ITRANS',unicode:'Unicode'};
  const fonts=Array.from(family.options,option=>option.value);
  const sections=new Set(['home','tester','document','compare']);
  const links=document.querySelectorAll('header nav a[href^="#"]');
  let active=false, restoring=false;

  function markSection(section) {
    for (const link of links) {
      if (link.hash==='#'+section) link.setAttribute('aria-current','location');
      else link.removeAttribute('aria-current');
    }
  }

  function save(section='') {
    if (restoring || !['https:','http:','file:'].includes(location.protocol)) return;
    active=true;
    markSection(section);
    const hash='#'+encodeURIComponent(family.value)+'/'+methods[latinInput.mode]+
      (section ? '/'+section : '');
    if (location.hash===hash) return;
    // Keep the path, query string and scroll position. One choice does not
    // need a new history entry each time a reader switches fonts.
    try { window.history.replaceState(window.history.state,'',hash); }
    catch { location.replace(hash); }
  }

  function restore() {
    const fragment=location.hash.slice(1);
    // Ordinary section links still get the browser's native anchor jump.
    if (sections.has(fragment)) {
      if (active) save(fragment==='home' ? '' : fragment);
      else markSection(fragment);
      return;
    }
    active=false;
    markSection('');
    const parts=fragment.split('/');
    if (parts.length!==2 && !(parts.length===3 && sections.has(parts[2]))) return;
    let name;
    try { name=decodeURIComponent(parts[0]).toLowerCase(); }
    catch { return; }
    const font=fonts.find(f=>f.toLowerCase()===name);
    const method=parts[1].toLowerCase();
    if (!font || !Object.hasOwn(methods,method)) return;
    active=true;
    restoring=true;
    try {
      if (family.value!==font) {
        family.value=font;
        family.dispatchEvent(new Event('change',{bubbles:true}));
      }
      latinInput.restoreMode(method);
    } finally {
      restoring=false;
    }
    const section=parts[2];
    if (section) {
      markSection(section);
      byId(section).scrollIntoView();
    }
  }

  family.addEventListener('change',()=>save());
  for (const label of Object.values(methods)) byId('use'+label).addEventListener('click',()=>save());
  window.addEventListener('hashchange',restore);
  restore();
})();
