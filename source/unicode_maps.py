"""Derive the offline text converter from the same profiles as the fonts."""
from mapping import CHILLU, ENC, VIR, PULLI
from profiles import FAMILIES, ASSIGNED, CONS, IV, DV, MOD, H, project
from nextfonts import LINEAR, EXPLICIT
from regional import EXTRA, join, terminal
from symbols import SVASTI, OM_FORMS


def conversion_tables():
    profiles = {}
    for family, (script, sc, language) in FAMILIES.items():
        # Brahmi needs no conversion. Kodava's drawing slots are private.
        if sc in ('Brah', 'Qaaa'):
            continue
        table = project(family)
        # Native decimal digits take priority over additive number signs.
        order = sorted(ASSIGNED, key=lambda b: 0x11052 <= ord(b) <= 0x1105A)
        mapped = {b: table[b] for b in order if table[b] != b}
        if family in OM_FORMS:
            mapped[SVASTI] = OM_FORMS[family]
        p = profiles[family] = {
            'name': 'Assamese' if language == 'as' else script,
            'code': sc, 'lang': language, 'map': mapped,
            'joins': {}, 'finals': {}, 'aliases': {},
        }
        if sc == 'Mlym':
            p['finals'] = {ENC[c] + PULLI: ch for c, ch in CHILLU.items()}
            p['aliases'] = {**ENC, **{c + VIR + '\u200d': ENC[ch] for c, ch in CHILLU.items()}}
        elif sc in LINEAR:
            p['linear'] = True
            p['explicit'] = sc in EXPLICIT
        elif family in EXTRA:
            # Joining and final forms can differ from a standalone virama.
            for c in CONS:
                if c not in mapped:
                    continue
                native = table[c]
                joined = join(sc, [native, native], table[H])
                suffix = joined[len(native):] if joined else None
                if suffix != table[H] + native:
                    p['joins'][c] = suffix
                for mark in (H, PULLI):
                    final = terminal(sc, native, table[mark])
                    if final and final != native + table[mark]:
                        p['finals'][c + mark] = final
                    if final is None:
                        p['noTerminal'] = True
    return dict(profiles=profiles, consonants=''.join(CONS), vowels=''.join(IV),
                signs=''.join(DV), marks=''.join(MOD), virama=H, pulli=PULLI)
