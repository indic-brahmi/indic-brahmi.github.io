// Both controls use the same list of real family names. Search text never
// enters the underlying select, so a partial match can't change a document.
function installFontPicker(select, onEscape) {
  'use strict';
  const box = byId('fontPicker').content.firstElementChild.cloneNode(true);
  const field = box.querySelector('input'), toggle = box.querySelector('button');
  const popup = box.querySelector('.fontPopup'), list = box.querySelector('[role=listbox]');
  const empty = box.querySelector('.noFonts'), status = box.querySelector('[role=status]');
  const label = select.labels[0];
  field.id = select.id + 'Search';
  list.id = select.id + 'Choices';
  label.htmlFor = field.id;
  list.setAttribute('aria-label',label.textContent);
  for (const control of [field,toggle]) control.setAttribute('aria-controls',list.id);
  select.after(box);
  select.hidden = true;

  const normalize = s => s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'')
    .replace(/[\s_-]+/g,' ').trim();
  const options = Array.from(family.options,(option,i) => {
    const {value:name, dataset:{code,search}} = option;
    const row = document.createElement('div');
    row.id = list.id + '-' + i;
    row.setAttribute('role','option');
    row.setAttribute('aria-label',name);
    const sample = document.createElement('span');
    sample.className = 'fontGlyph';
    sample.setAttribute('aria-hidden','true');
    sample.lang = 'und-Brah';
    sample.style.fontFamily = '"'+name+'", serif';
    sample.textContent = '𑀓𑀺';
    const title = document.createElement('span');
    title.className = 'fontName';
    title.textContent = name;
    const tag = document.createElement('span');
    tag.className = 'fontCode';
    tag.textContent = code;
    row.append(sample,title,tag);
    row.addEventListener('click',() => choose(name));
    return {name,row,key:normalize(name),terms:normalize([name,code,search].join(' '))};
  });
  let matches=[], active=-1;

  function sync() {
    if (popup.hidden) field.value = select.selectedOptions[0]?.textContent || '';
  }
  function expanded(value) {
    popup.hidden = !value;
    for (const control of [field,toggle]) control.setAttribute('aria-expanded',String(value));
    toggle.setAttribute('aria-label',value ? 'Hide fonts' : 'Show fonts');
  }
  function close() {
    expanded(false);
    field.removeAttribute('aria-activedescendant');
    status.textContent = '';
    sync();
    if (document.activeElement===field) field.select();
  }
  function choose(name) {
    select.value = name;
    close();
    select.dispatchEvent(new Event('change',{bubbles:true}));
  }

  // Fit above or below the input, including when a phone keyboard opens.
  function position() {
    if (popup.hidden) return;
    const rect = field.getBoundingClientRect(), view = window.visualViewport;
    const top = view?.offsetTop || 0, bottom = top + (view?.height || window.innerHeight);
    const below = bottom-rect.bottom, above = rect.top-top;
    const flip = below<270 && above>below;
    popup.classList.toggle('above',flip);
    popup.style.setProperty('--available',Math.max(84,Math.floor((flip?above:below)-24))+'px');
  }
  function highlight(index) {
    if (active>=0) matches[active].row.setAttribute('aria-selected','false');
    active = index;
    if (index<0) {
      field.removeAttribute('aria-activedescendant');
      return;
    }
    const row = matches[index].row;
    row.setAttribute('aria-selected','true');
    field.setAttribute('aria-activedescendant',row.id);
    const r = row.getBoundingClientRect(), bounds = list.getBoundingClientRect();
    if (r.top<bounds.top) list.scrollTop -= bounds.top-r.top;
    else if (r.bottom>bounds.bottom) list.scrollTop += r.bottom-bounds.bottom;
  }
  function filter() {
    const query = normalize(field.value);
    const parts = query.split(' ');
    highlight(-1);
    matches = options.filter(item => parts.every(term => item.terms.includes(term)));
    if (query) {
      const rank = item => item.key===query ? 0 : item.key.startsWith(query) ? 1 :
        item.terms.split(' ').includes(query) ? 2 : 3;
      matches.sort((a,b)=>rank(a)-rank(b));
    }
    for (const item of matches) {
      item.row.toggleAttribute('data-current',item.name===select.value);
      item.row.setAttribute('aria-selected','false');
    }
    list.replaceChildren(...matches.map(item=>item.row));
    list.scrollTop = 0;
    empty.hidden = Boolean(matches.length);
    status.textContent = matches.length ? matches.length+(matches.length===1?' font':' fonts') : empty.textContent;
    expanded(true);
    position();
    const current = query ? 0 : matches.findIndex(item=>item.name===select.value);
    highlight(matches.length ? Math.max(0,current) : -1);
  }
  function open() {
    field.value = '';
    filter();
  }
  field.addEventListener('focus',()=>field.select());
  field.addEventListener('click',()=>{ if (popup.hidden) open(); });
  field.addEventListener('input',filter);
  field.addEventListener('blur',close);
  // An option click must finish before blur dismisses the list. Leave touch
  // scrolling native and keep keyboard focus on the editable search field.
  box.addEventListener('mousedown',e=>{
    if (e.target!==field) e.preventDefault();
  });
  toggle.addEventListener('click',()=>{
    field.focus({preventScroll:true});
    if (popup.hidden) open(); else close();
  });
  field.addEventListener('keydown',e=>{
    if (e.isComposing || e.keyCode===229 || e.ctrlKey || e.metaKey) return;
    if (e.key==='ArrowDown' || e.key==='ArrowUp') {
      e.preventDefault();
      if (popup.hidden) open();
      else if (matches.length) highlight((active+(e.key==='ArrowDown'?1:-1)+matches.length)%matches.length);
    } else if (e.key==='Enter') {
      e.preventDefault();
      if (popup.hidden) open();
      else if (active>=0) choose(matches[active].name);
    } else if (e.key==='Escape' && !popup.hidden) {
      e.preventDefault();
      close();
      onEscape?.();
    } else if (e.key==='Tab' && !popup.hidden) close();
  });
  for (const view of [window,window.visualViewport]) {
    view?.addEventListener('resize',position);
    view?.addEventListener('scroll',position,{passive:true});
  }
  select.addEventListener('change',sync);
  sync();
  return sync;
}
