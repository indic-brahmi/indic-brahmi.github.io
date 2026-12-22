# Indic Brahmi

[Open the editor](https://indic-brahmi.github.io/) · [About the project](https://indic-brahmi.github.io/indic-brahmi/) · [Compare all 34 fonts](https://indic-brahmi.github.io/#compare) · [Download the desktop fonts](https://indic-brahmi.github.io/Indic-Brahmi-Fonts.zip)

Indic Brahmi is an experiment in using **Brahmi as a common script for Indic languages**. It stores text in Unicode Brahmi and implements Malayalam, Devanagari, Tamil, Kannada and other writing systems as **fonts of Brahmi**.

Suppose you understand spoken Malayalam but find Devanagari easier to read. You can choose the Devanagari font for a Malayalam passage while someone else reads the same passage in the Malayalam font. You both read the same words in the same language. Only the letter shapes change.

## Try it

1. Open the [editor with Malayalam-Brahmi selected](https://indic-brahmi.github.io/#Malayalam-Brahmi/ISO). Type `ki` in **Input**.
2. Look below **Brahmi preview**. You’ll see the codes for ka (`U+11013`) and the vowel sign i (`U+1103A`). Together they form **𑀓𑀺**.
3. Change **Display font**. Watch the shape of the syllable change while the two code points stay the same.

| Display font | What you see | Stored text |
| --- | --- | --- |
| Brahmi | 𑀓𑀺 | 𑀓𑀺 |
| Malayalam-Brahmi | കി | 𑀓𑀺 |
| Nagari-Brahmi | कि | 𑀓𑀺 |
| Tamil-Brahmi | கி | 𑀓𑀺 |
| Kannada-Brahmi | ಕಿ | 𑀓𑀺 |
| Telugu-Brahmi | కి | 𑀓𑀺 |

The middle column uses each script’s own Unicode characters to illustrate the visible forms on GitHub. In the [live comparison](https://indic-brahmi.github.io/#compare), every font receives the same two Brahmi characters.

Now choose the **ka kha ga gha** sample. Malayalam-Brahmi shows **ക ഖ ഗ ഘ**. Tamil-Brahmi shows **க க க க**. Switch back to Malayalam and all four distinctions reappear. The original text still contains **𑀓 𑀔 𑀕 𑀖**.

[How the fonts work](#how-the-fonts-work) · [Input methods](#input-methods) · [Copying and saving](#copying-and-saving) · [Font families](#font-families) · [Coverage and limits](#coverage-and-limits) · [Desktop and web use](#using-the-fonts-outside-the-editor) · [Building and testing](#building-and-testing)

## How the fonts work

Many scripts derived from Brahmi have corresponding consonants, vowel signs and viramas. Indic Brahmi uses these correspondences to decide which shapes a font should draw. The collection also explores how to display the same text in alphabets such as Ol Chiki.

The editor encodes input as [Unicode Brahmi](https://www.unicode.org/charts/PDF/U11000.pdf). Its [ISO 15924](https://unicode.org/iso15924/iso15924-codes.html) code is `Brah` (300). The Latin input methods adapt [ISO 15919](https://www.iso.org/standard/28333.html) and the [ITRANS tables](https://www.aczoom.com/itrans/online/itrans6/itrans-tables.html) to the project’s repertoire. The project defines the correspondences between scripts.

Each font maps the same input characters to its own glyphs. OpenType rules handle sequences such as a consonant with a vowel sign or a group of consonants forming a conjunct. The vowel sign in **𑀓𑀺** follows the consonant in storage even when a font draws it to the left, as in **कि**.

In the Ol Chiki view, the font supplies the inherent vowel of a bare Brahmi consonant. A vowel sign replaces that vowel and a virama removes it. The three inputs **𑀓**, **𑀓𑀺** and **𑀓𑁆** therefore appear as **ᱠᱚ**, **ᱠᱤ** and **ᱠ**. A one-to-one table of letters would miss this distinction.

The shaping rules live in the fonts, so they also work outside the editor in applications that support OpenType shaping for Brahmi. The editor’s [text converter](source/unicode_codec.js) handles a separate task, importing and exporting text in other scripts. It uses [32 conversion profiles](source/unicode_maps.py) derived from the font mappings. Brahmi needs no conversion. The Kodava Lipi draft uses internal drawing slots, so its **Copy Unicode** button is disabled.

## Input methods

The editor runs in a browser and includes all 34 web fonts. Choose an input method and type or paste into **Input**. The preview and the comparison samples update together.

| Input | What to enter |
| --- | --- |
| [ISO 15919](https://indic-brahmi.github.io/#Malayalam-Brahmi/ISO) | Latin letters with diacritics, such as `maḻa`. Use **Special letters** to insert them. |
| [ITRANS](https://indic-brahmi.github.io/#Malayalam-Brahmi/ITRANS) | Case-sensitive ASCII spellings, such as `mazha`. Open **ITRANS keys** for the available codes. |
| [Unicode](https://indic-brahmi.github.io/#Malayalam-Brahmi/Unicode) | Text such as **മഴ** in a supported script. The editor recognises the script and converts the input to Brahmi. You can paste several scripts together. |

You can also edit the Brahmi preview directly. When you switch input methods, the editor offers a Latin spelling only if typing it would reproduce the same Brahmi characters. The original text stays available in the preview.

### Typing examples

| ISO 15919 | ITRANS | Malayalam-Brahmi |
| --- | --- | --- |
| `ka ki k` | `ka ki k.h` | ക കി ക് |
| `maḻa` | `mazha` | മഴ |
| `śrī` | `shrI` | ശ്രീ |
| `kṣētra` | `kShEtra` | ക്ഷേത്ര |
| `malayāḷaṁ` | `malayALaM` | മലയാളം |
| `namaskāraṁ` | `namaskAraM` | നമസ്കാരം |

In **ISO 15919**, `ka` includes the inherent vowel and `k` ends in a virama. Use `r̥` for vocalic r, `ḷ` for ള and `ḻ` for ഴ. The editor accepts both `ṁ` and `ṃ` for anusvara. A colon separates letters that would otherwise combine, as in `a:i` or `k:ha`.

In **ITRANS**, a final consonant has an implicit a. Append `.h` for a virama. Use `A I U` or `aa ii uu` for long vowels, `M` for anusvara and `H` for visarga. An underscore separates adjacent codes, as in `ga_ii`. The default distinguishes `e o` from `E O` or `ee oo`. With **Read e and o as long vowels** enabled, `namaste` gives the same result as `namastE` with the default settings.

Select a letter or place the cursor after it to see **Try** and **Half**. For example, in ITRANS, select the `s` in `siva` and choose `shi` to get `shiva`. **Half** replaces the vowel or ending with a virama.

### Malayalam endings and chillus

With Malayalam-Brahmi selected or **Malayalam endings** enabled, **Chillu** offers the available forms. In either Latin input method, `r::` requests ർ and `r.h` requests ര്. The explicit ending applies to that consonant alone.

**Malayalam endings** also applies word-final rules as you type. A vowel followed by a final m takes anusvara. Final n, ṇ, r, l and ḷ take chillu forms. Try `malayāḷam` for മലയാളം or `avan` for അവൻ. This option works independently of the display font.

### Handwritten śrī and symbol shortcuts

Type a shortcut in **Input** or in the document. The closing colon completes it. In **Input**, type `:` at the start of a word to see suggestions. These shortcuts work in all three input modes.

| Shortcut | What it does |
| --- | --- |
| `:sri:` | Requests the [continuous handwritten ശ്രീ](source/malayalam-shri.svg) in Malayalam-Brahmi. For ordinary ശ്രീ, use `śrī` in ISO 15919 or `shrI`, `shrii` or `SRI` in ITRANS. |
| `:aum:`, `:om:`, `:swastika:` | Insert the shared sign ࿗ (`U+0FD7`). Brahmi shows the right-facing swastika with dots. Eight fonts show a local Om form. |

The handwritten form uses **𑀰𑁆𑀭𑀻** followed by a zero-width joiner (`U+200D`). **Copy Brahmi** preserves the joiner. In Malayalam, **Copy Unicode** gives **ശ്രീ** for both forms.

The shared sign is a project convention. Its local forms are Nagari ॐ, Gujarati ૐ, Tamil ௐ, Tibetan ༀ, Grandhi 𑍐, Tirhuta 𑓇, Warang Citi 𑣿 and Gunjala Gondi 𑶘. **Copy Unicode** exports the local character where available. Pasting one of these characters into Unicode input restores the shared sign. To spell out the syllable, type `ōṁ` in ISO 15919 or `OM` in ITRANS.

## Copying and saving

There are two ways to take text out of the editor. Both use Unicode. The difference is which characters you keep.

| Choose | What goes on the clipboard | When to use it |
| --- | --- | --- |
| **Copy Brahmi** | The original Brahmi text and, for rich-text paste, the display font name | Keep editing the same text in different fonts or preserve distinctions hidden by the current font. |
| **Copy Unicode** | Plain text in the displayed script, such as **കി** for Malayalam or **कि** for Devanagari | Send a message, search in that script or use an app that has no Indic Brahmi fonts. |

A plain-text paste of **Copy Brahmi** keeps the Brahmi characters and drops the font choice. A rich-text paste needs the selected font installed in the receiving application. Search, sorting, spell checkers and screen readers work with the stored characters.

**Keep a Brahmi copy if you need to recover the original letters.** In the Tamil example above, exporting **க க க க** and pasting it back gives four instances of ka. The exported text has no way to distinguish the other three letters. When starting from a modern script, retain the original spelling too if the exact characters matter.

### Write a document in several fonts

1. Choose **Insert in editor** above the preview or **+ Insert** on a comparison card. **Insert example** shows four words in different fonts on one line.
2. Select a passage and change **Font**. With only the cursor in the document, the choice applies to the next text you type. **Clear** empties the input and preview while leaving the document intact.
3. Use **Copy Rich Text** for the whole document or the usual copy shortcut for a selection. **Copy Unicode** converts the selection, or the whole document when nothing is selected. Each passage follows its own font.
4. Choose **Save HTML** before closing the page. The file contains your document, the editor and all 34 web fonts. Reopen it to continue offline and save again after editing. There is no autosave.

Text pasted directly into the document keeps its original characters. To change the script of an existing word, paste it into **Unicode** input first, then insert the Brahmi preview.

A bookmark remembers the font and input method, as in [Malayalam with ITRANS](https://indic-brahmi.github.io/#Malayalam-Brahmi/ITRANS). The address contains no document text.

## Font families

Search **Display font** by family, script, code or language. For example, `Mlym` finds Malayalam, `Ho` finds Warang Citi and `Gondi` finds two independent writing systems. The font names below open the editor with that family selected.

The samples show the reference spellings of **𑀓𑀺** (*ki*) and **𑀮𑀺𑀧𑀺** (*lipi*). If your device lacks a font for a script, see the [comparison sheet](Indic-Brahmi.png) or the [live samples](https://indic-brahmi.github.io/#compare).

| Family | Display | Display code | ki | lipi |
| --- | --- | --- | --- | --- |
| [Brahmi](https://indic-brahmi.github.io/#Brahmi/ISO) | Brahmi | Brah | 𑀓𑀺 | 𑀮𑀺𑀧𑀺 |
| [Malayalam-Brahmi](https://indic-brahmi.github.io/#Malayalam-Brahmi/ISO) | Malayalam | Mlym | കി | ലിപി |
| [Grandhi-Brahmi](https://indic-brahmi.github.io/#Grandhi-Brahmi/ISO) | Grantha | Gran | 𑌕𑌿 | 𑌲𑌿𑌪𑌿 |
| [Tamil-Brahmi](https://indic-brahmi.github.io/#Tamil-Brahmi/ISO) | Modern Tamil | Taml | கி | லிபி |
| [Telugu-Brahmi](https://indic-brahmi.github.io/#Telugu-Brahmi/ISO) | Telugu | Telu | కి | లిపి |
| [Nagari-Brahmi](https://indic-brahmi.github.io/#Nagari-Brahmi/ISO) | Devanagari | Deva | कि | लिपि |
| [Gurumukhi-Brahmi](https://indic-brahmi.github.io/#Gurumukhi-Brahmi/ISO) | Gurmukhi | Guru | ਕਿ | ਲਿਪਿ |
| [Bengali-Brahmi](https://indic-brahmi.github.io/#Bengali-Brahmi/ISO) | Bengali | Beng | কি | লিপি |
| [Assamese-Brahmi](https://indic-brahmi.github.io/#Assamese-Brahmi/ISO) | Assamese | Beng | কি | লিপি |
| [Tigalari-Brahmi](https://indic-brahmi.github.io/#Tigalari-Brahmi/ISO) | Tulu-Tigalari | Tutg | 𑎒𑎹 | 𑎭𑎹𑎦𑎹 |
| [Meitei-Brahmi](https://indic-brahmi.github.io/#Meitei-Brahmi/ISO) | Meetei Mayek | Mtei | ꯀꯤ | ꯂꯤꯄꯤ |
| [Ahom-Brahmi](https://indic-brahmi.github.io/#Ahom-Brahmi/ISO) | Ahom | Ahom | 𑜀𑜢 | 𑜎𑜢𑜆𑜢 |
| [Chakma-Brahmi](https://indic-brahmi.github.io/#Chakma-Brahmi/ISO) | Chakma | Cakm | 𑄇𑄨 | 𑄣𑄨𑄛𑄨 |
| [Sylheti-Brahmi](https://indic-brahmi.github.io/#Sylheti-Brahmi/ISO) | Syloti Nagri | Sylo | ꠇꠤ | ꠟꠤꠙꠤ |
| [Lepcha-Brahmi](https://indic-brahmi.github.io/#Lepcha-Brahmi/ISO) | Lepcha | Lepc | ᰀᰧ | ᰜᰧᰎᰧ |
| [Limbu-Brahmi](https://indic-brahmi.github.io/#Limbu-Brahmi/ISO) | Limbu | Limb | ᤁᤡ | ᤗᤡᤐᤡ |
| [Tibetan-Brahmi](https://indic-brahmi.github.io/#Tibetan-Brahmi/ISO) | Tibetan | Tibt | ཀི | ལིཔི |
| [Saurashtra-Brahmi](https://indic-brahmi.github.io/#Saurashtra-Brahmi/ISO) | Saurashtra | Saur | ꢒꢶ | ꢭꢶꢦꢶ |
| [Tirhuta-Brahmi](https://indic-brahmi.github.io/#Tirhuta-Brahmi/ISO) | Tirhuta | Tirh | 𑒏𑒱 | 𑒪𑒱𑒣𑒱 |
| [Kannada-Brahmi](https://indic-brahmi.github.io/#Kannada-Brahmi/ISO) | Kannada | Knda | ಕಿ | ಲಿಪಿ |
| [Gujarati-Brahmi](https://indic-brahmi.github.io/#Gujarati-Brahmi/ISO) | Gujarati | Gujr | કિ | લિપિ |
| [Odia-Brahmi](https://indic-brahmi.github.io/#Odia-Brahmi/ISO) | Odia | Orya | କି | ଲିପି |
| [Masaram-Gondi-Brahmi](https://indic-brahmi.github.io/#Masaram-Gondi-Brahmi/ISO) | Masaram Gondi | Gonm | 𑴌𑴲 | 𑴧𑴲𑴠𑴲 |
| [Gunjala-Gondi-Brahmi](https://indic-brahmi.github.io/#Gunjala-Gondi-Brahmi/ISO) | Gunjala Gondi | Gong | 𑵱𑶋 | 𑵵𑶋𑶅𑶋 |
| [Warang-Citi-Brahmi](https://indic-brahmi.github.io/#Warang-Citi-Brahmi/ISO) | Warang Citi | Wara | 𑣌𑣂 | 𑣚𑣂𑣘𑣂 |
| [Ol-Chiki-Brahmi](https://indic-brahmi.github.io/#Ol-Chiki-Brahmi/ISO) | Ol Chiki | Olck | ᱠᱤ | ᱞᱤᱯᱤ |
| [Nag-Mundari-Brahmi](https://indic-brahmi.github.io/#Nag-Mundari-Brahmi/ISO) | Nag Mundari | Nagm | 𞓢𞓚 | 𞓒𞓚𞓑𞓚 |
| [Ol-Onal-Brahmi](https://indic-brahmi.github.io/#Ol-Onal-Brahmi/ISO) | Ol Onal | Onao | 𞗣𞗜 | 𞗚𞗜𞗞𞗜 |
| [Tolong-Siki-Brahmi](https://indic-brahmi.github.io/#Tolong-Siki-Brahmi/ISO) | Tolong Siki (draft) | Tols | 𑷊𑶰 | 𑷑𑶰𑶶𑶰 |
| [Sora-Sompeng-Brahmi](https://indic-brahmi.github.io/#Sora-Sompeng-Brahmi/ISO) | Sora Sompeng | Sora | 𑃟𑃤 | 𑃘𑃤𑃛𑃤 |
| [Kodava-Brahmi](https://indic-brahmi.github.io/#Kodava-Brahmi/ISO) | Kodava Lipi (draft) | Qaaa | [See sheet](Indic-Brahmi.png) | [See sheet](Indic-Brahmi.png) |
| [Wancho-Brahmi](https://indic-brahmi.github.io/#Wancho-Brahmi/ISO) | Wancho | Wcho | 𞋔𞋜 | 𞋈𞋜𞋊𞋜 |
| [Tangsa-Brahmi](https://indic-brahmi.github.io/#Tangsa-Brahmi/ISO) | Tangsa | Tnsa | 𖪠𖪀 | 𖪮𖪀𖪧𖪀 |
| [Toto-Brahmi](https://indic-brahmi.github.io/#Toto-Brahmi/ISO) | Toto | Toto | 𞊔𞊡 | 𞊠𞊡𞊐𞊡 |

The display code identifies the script a font draws. All 34 families use `Brah` as the stored script. Bengali and Assamese share the display code `Beng` and use different mappings for ra and va. Tamil-Brahmi displays modern Tamil forms. Tolong Siki and Kodava Lipi use provisional drawings. `Qaaa` is the project’s private label for Kodava Lipi.

## Coverage and limits

Every font covers the 115 assigned characters in the Brahmi block used by the project. Coverage of that block tells you which characters the font can display. Each language still needs review by readers who know its spelling, pronunciation and writing conventions.

- **Missing equivalents.** When a letter has no suitable equivalent, the font keeps its Brahmi shape. For example, Ol Chiki shows ka and ga in Ol Chiki but keeps kha and gha in Brahmi. Dependent signs stay with a retained Brahmi base. The preview identifies retained characters.
- **Shared shapes.** A display can merge distinctions, as in the Tamil example. The converter recognises composed and decomposed input and chooses a consistent spelling when several originals are possible.
- **Conjuncts and endings.** Fonts support selected consonant clusters, vowel combinations and word endings. Longer clusters may break into smaller groups or show a visible virama.
- **Language-specific information.** A font cannot infer missing distinctions such as lexical tone. The Latin input methods cover the shared repertoire and common signs. They leave unfamiliar input visible.

<details>
<summary>Examples of script-specific conventions</summary>

- **Malayalam and Tamil.** The Brahmi letter at `U+11035` gives ഴ and ழ. The Malayalam view uses Brahmi E and O for ഏ and ഓ, and `U+11071` through `U+11074` for short e and o and their dependent signs. The ordinary virama is `U+11046`. After a supported consonant, `U+11070` requests a Malayalam chillu. For example, **𑀦𑁰** gives **ൻ**. See the [Malayalam mapping](fonts/Malayalam-Brahmi.tsv).
- **Gondi.** Masaram Gondi distinguishes joining and final signs. Gunjala Gondi has an independent mapping and letter order. See [Unicode chapter 13](https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-13/).
- **Meetei Mayek, Chakma and Tulu-Tigalari.** Meitei-Brahmi uses lonsum final forms for selected consonants. Chakma distinguishes joining from visible vowel cancellation. Tigalari-Brahmi uses `U+113D0` for joining and `U+113CE` for a final virama. See [Unicode chapter 15](https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-15/).
- **Ahom, Limbu, Lepcha and Tibetan.** The first three support selected medial forms. Tibetan supports a subset of Sanskrit-style stacks.
- **Warang Citi, Ol Chiki, Tolong Siki and Sora Sompeng.** The Warang Citi font writes an explicit a to preserve the distinction between a bare consonant and one with a virama. Ol Chiki and Tolong Siki use selected vowel-length sequences. Sora Sompeng retains the inherent vowel on a bare consonant and shows an explicit Brahmi virama when supplied.
- **Tangsa, Wancho and Toto.** The Tangsa font uses the Z series for the five basic vowels. These mappings cannot reconstruct tone or breathiness from the Brahmi input.

</details>

### Languages and scripts of India

The [language and script directory](https://indic-brahmi.github.io/India-Languages.html) helps identify languages, writing systems and gaps in coverage. It brings together [117 SPPEL entries](India-SPPEL.csv), [99 non-scheduled Census groups](India-Non-Scheduled.csv), [270 named mother tongues](research/Census-Mother-Tongues.csv) and [557 catalogue records](India-Languages.csv). These lists overlap. The directory also shows native-script samples for 13 scripts outside the font collection.

See the [research notes](research/README.md) for sources, selection criteria, data files and open questions. For example, the directory connects Ho with Warang Citi, Santali with Ol Chiki, Mundari with Nag Mundari, Bhumij with Ol Onal, Kurukh with Tolong Siki and Sora with Sora Sompeng.

### Help review a mapping

Try a familiar word, a difficult conjunct or a name in the [editor](https://indic-brahmi.github.io/). If a form looks wrong, please [report an example](https://github.com/indic-brahmi/indic-brahmi.github.io/issues) with the language, input method, exact input, selected font, what you saw and what you expected. A screenshot is especially helpful for letter shapes and joins.

## Using the fonts outside the editor

### Desktop and offline use

[Download all 34 TrueType fonts](https://indic-brahmi.github.io/Indic-Brahmi-Fonts.zip) or click an individual font name in the editor’s **Compare all 34** section. The ZIP includes the font licence and comparison sheet. Install the TTF files you need, then paste with **Keep Source Formatting** where available.

To work offline, open [Indic-Brahmi.html](Indic-Brahmi.html) from a local copy of the repository. It includes the editor and all web fonts. Keep the [fonts directory](fonts/), [ZIP](Indic-Brahmi-Fonts.zip) and [About page](about.html) alongside it for local downloads and navigation.

### Web pages

Serve the [WOFF2 files](fonts/) with your page. The two spans below contain exactly the same text. A browser with the fonts loaded displays **കി** and **कि**.

```html
<style>
  @font-face {
    font-family: "Malayalam-Brahmi";
    src: url("fonts/Malayalam-Brahmi.woff2") format("woff2");
  }
  @font-face {
    font-family: "Nagari-Brahmi";
    src: url("fonts/Nagari-Brahmi.woff2") format("woff2");
  }
</style>
<span lang="und-Brah" style="font-family: Malayalam-Brahmi">𑀓𑀺</span>
<span lang="und-Brah" style="font-family: Nagari-Brahmi">𑀓𑀺</span>
```

## Building and testing

The repository includes the built site, the fonts and their source files. You can open [index.html](index.html) directly. To change the site, edit the [editor template](source/specimen.html.in), [About template](source/about.html.in) or [source scripts](source/), then regenerate the HTML.

| File | Contents |
| --- | --- |
| [families.json](families.json) | Stored script, display codes, source faces and output paths for every family |
| [mapping.tsv](mapping.tsv) | Reference correspondences for individual Brahmi characters |
| [preserved.tsv](preserved.tsv) | Characters that retain their Brahmi forms in each display font |
| [source/profiles.py](source/profiles.py) | Shared input conventions and script mappings |
| [source/families.py](source/families.py) | Font compiler and mapping table generator |
| [source/malayalam.py](source/malayalam.py) | Malayalam shaping rules, chillus and the handwritten śrī ligature |
| [verification.txt](verification.txt) | Recorded checks of fonts, input methods, conversion and editor behaviour |

The base family keeps Noto Sans Brahmi shaping. Malayalam-Brahmi uses its own substitutions and the source font’s positioning. For other families, HarfBuzz shapes representative syllables in the display script at build time. FontTools packages the glyphs, spacing and OpenType rules so the font can display Brahmi text independently of the editor.

### Build from source

Run the following commands from the repository root with Python 3.12. The source fonts and their [checksums](source/checkpoints.txt) are included.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r source/requirements.txt
.venv/bin/python source/families.py
.venv/bin/python source/specimen.py
.venv/bin/python source/coverage.py
```

Pass a family name such as `Malayalam-Brahmi` to `source/families.py` to build one family. The full build also regenerates the mapping tables. After changing a font, run `source/specimen.py` to refresh the editor, About page and desktop ZIP. The language directory is generated by `source/coverage.py`.

To refresh the comparison sheet, use Typst before running `source/specimen.py` so the ZIP contains the updated image.

```sh
typst compile --ignore-system-fonts --font-path fonts --ppi 125 source/comparison.typ Indic-Brahmi.png
```

### Verify the fonts and editor

The JavaScript tests use Node.js 22.22 or a compatible version. The editor and download tests use jsdom. Run the font and conversion checks in the same Python environment as the build.

```sh
npm install --no-save --no-package-lock jsdom@29.1.1
node source/verify_demo.js
node source/verify_editor.js
node source/verify_downloads.js
node source/verify_directory.js
.venv/bin/python source/verify_unicode.py
.venv/bin/python source/verify_latin.py
.venv/bin/python source/verify.py --deep
.venv/bin/python source/verify_malayalam.py --deep
.venv/bin/python source/verify_preserved.py
```

On macOS, add `--apple` to the Latin and deep shaping checks to compare with Core Text through a compatible `hb-shape`. The browser tests simulate clipboard and download operations. Comparisons against source fonts check implementation consistency. Native readers are essential for evaluating the mappings themselves.

### Site and portable edition

GitHub Pages serves the repository root. [index.html](index.html) and [Indic-Brahmi.html](Indic-Brahmi.html) are identical editor files. The site also includes [about.html](about.html), [India-Languages.html](India-Languages.html), the fonts, ZIP, favicons and `.nojekyll`. The [standalone About site](https://indic-brahmi.github.io/indic-brahmi/) has its [own repository](https://github.com/indic-brahmi/indic-brahmi).

To embed the desktop downloads in a portable editor, build into a separate directory and keep the generated HTML files together.

```sh
.venv/bin/python source/desktop.py ../portable
node source/verify_downloads.js ../portable/Indic-Brahmi.html
```

## Sources and licence

The fonts, modifications, font sources and build scripts are distributed under the [SIL Open Font License 1.1](OFL.txt). The [research data](research/README.md#credits) have separate credits and licences.

- [Noto Sans Brahmi](https://github.com/notofonts/brahmi/releases/tag/NotoSansBrahmi-v2.004) supplies the Brahmi forms. [Noto Serif Malayalam](https://github.com/notofonts/malayalam) supplies the Malayalam outlines. The project uses the regular instance at weight 400.
- The [Noto fonts collection](https://github.com/notofonts/noto-fonts) supplies the other regional faces apart from Tulu-Tigalari and the two draft designs. See the [source fonts](source/upstream/) and [family manifest](families.json) for individual files. Each face retains its original copyright notice.
- [Mallige Unicode](https://github.com/TantryTuluFonts/Mallige_unicode) by Prahlad Prasad Tantry supplies Tulu-Tigalari. Its [original licence notice](source/OFL-Mallige.txt) accompanies the project.
- The Tolong Siki draft follows the [Unicode Tolong Siki inventory](https://www.unicode.org/charts/PDF/U11DB0.pdf). The Kodava Lipi draft draws on [Symphonicallyu’s CC0 chart](https://commons.wikimedia.org/wiki/File:Kodava_Elth.png) and the [Kodava letter and vowel chart](https://www.omniglot.com/writing/kodavalipi.htm).
- [prepare.py](source/prepare.py) prepares the Gondi and Nag Mundari source faces from [research/native](research/native/). [drafts.py](source/drafts.py) generates the two draft designs.
