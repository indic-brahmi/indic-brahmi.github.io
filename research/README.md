# Languages and scripts of India

Open [India-Languages.html](../India-Languages.html) offline. Choose **SPPEL** for smaller communities, **Census groups** for the 99 non-scheduled entries, **Mother tongues** to see names grouped under a larger heading, or **Language records** to look beyond the Census threshold. The **Scripts** tab identifies missing fonts. The **CIIL resources** tab lists materials to look for. CSV export includes every filtered result, including those on other pages.

## How to read the lists

These sources answer different questions. Their counts overlap and cannot be added. No single source enumerates every language used today. Statehood is a poor proxy for support. Some scheduled languages have writing traditions that need separate attention, and a non-scheduled group may be widely represented.

| Source | What was included | Limitation |
| --- | --- | --- |
| [Census of India 2011, Language Paper 1 of 2018, Statement 1](https://censusindia.gov.in/nada/index.php/catalog/42458/download/46089/C-16_25062018.pdf) | 22 scheduled and 99 non-scheduled groups, plus 270 named returns | Names are separately published at 10,000 speakers nationally. Group totals include residual returns. These are language responses, never script readership. |
| [Ministry of Tribal Affairs, 4 December 2025, Annexure I](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2198869) | All 117 first-phase SPPEL names and the six zones | A documentation programme with a focus on smaller languages. Some rows refer to related or overlapping names. |
| [CIIL resources, Annexures II and III](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2198869) | 76 archive labels and the 127 numbered primer entries for 116 language groups | The body and annex give different overall primer counts. This register follows the numbered annex. At the November 2025 snapshot, 119 entries were released, 7 unpublished and 1 planned. Title labels can identify a second language. Inspect the source pages to establish the script. |
| [Glottolog 5.4](https://github.com/glottolog/glottolog-cldf) | 519 language-level records with IN in Countries | Includes historical forms, classification records and sign languages. A country association can also cover cross-border languages. |
| [SIL LangTags](https://github.com/silnrsi/langtags/blob/master/doc/langtags.md) | Entries where India is the primary region or included among the other regions | A tag records a possible writing system. It can reflect another country, scholarship, past usage or a broader language identifier. Local adoption needs independent evidence. |
| [ISO 15924](https://unicode.org/iso15924/iso15924-codes.html) and [Unicode](https://www.unicode.org/versions/Unicode17.0.0/) | Standard codes and script descriptions | A code does not imply use in Indian schools or the availability of a suitable font. |

### What the numbers mean

- **452** of the 519 Glottolog records are classified as spoken first languages and have a global AES status other than extinct. There are 193 classified as not endangered, 134 threatened, 112 shifting, 7 moribund and 6 nearly extinct. The last four classes yield a 259-record research filter. Global vitality is different from the degree of digital support in India.
- The other Glottolog entries include 32 with the global label extinct across categories, 4 classified as sign languages and 31 further records. The filters are descriptive. A language can have an active revival or a living literary tradition despite its AES status.
- Joining on the exact ISO 639-3 code adds 38 records from LangTags without a matching identifier in this Glottolog subset. For example, a macrolanguage can have a different code from its constituent varieties. The 557 rows therefore cannot be read as a count of distinct living languages. Glottocodes preserve entries without an ISO identifier.
- Among the 452 spoken records, 357 have at least one specific script tag in this extract. The other 95 have an absent match or only a non-specific flag. A missing tag can reflect a code mismatch, for example Odia versus its macro entry. No judgement about literacy follows.
- The project retains only **Tulu-Tigalari (Tutg)** for Tulu. The filtered LangTags table has 776 rows. It contains 693 distinct language-code and specific-script pairs and 75 specific script codes. Zyyy, Zzzz and Zxxx are preserved as metadata. These 75 include historical and international scripts. They do not constitute a count of scripts in everyday use in India.
- The 34 experimental fonts have 33 display entries. Bengali and Assamese share one code. The register covers 75 specific catalogue codes and a private project label, Qaaa, for Kodava Lipi. There are 32 catalogue scripts with a Brahmi display, 13 with native samples only and 30 without a sample. The directory also includes the Kodava display. Each native sample shows five letters in its original encoding.

- The Census links, SPPEL links and 45-record review list are editorial leads. Identifiers are provisional. The SPPEL list retains its original 117 entries, with 70 possible related records and 56 having at least one specific script lead. The Census table has script leads for 114 of 121 groups. The other entries remain visible. No populations have been transferred from one taxonomy to another.
- Matching a script code only identifies a candidate font. A script shared by several languages may require different marks, spelling rules, joining, forms or tone notation. The same code may also describe alternate writing practices. Each language needs its own review.

## A few instructive cases

**Chakma and Saurashtra.** The Census lists them under Bengali and Gujarati respectively. The project gives Chakma and Saurashtra separate displays so a broad Census heading cannot hide their scripts.

**Bhumij and Mundari.** [WALS](https://wals.info/languoid/lect/wals_code_bhu) points Bhumij to the same identifier as Mundari. The Census has two groups. The script register distinguishes Ol Onal for Bhumij from Nag Mundari for Mundari. See [Unicode, chapter 13](https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-13/).

**Gondi, Ho, Santali, Kurukh and Sora.** The project includes separate Gunjala Gondi and Masaram Gondi views. It pairs Ho with Warang Citi, Santali with Ol Chiki, Kurukh with a Tolong Siki draft and Sora with Sora Sompeng. Review the treatment of inherent and explicit vowels with readers.

**Northeast and eastern Himalayan communities.** The directory separates Meetei Mayek, Chakma, Syloti Nagri, Ahom, Lepcha, Limbu and Tibetan. Tai Khamti, Aiton and Phake have script-specific needs within Myanmar encoding. Check the [Unicode Myanmar chapter](https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-16/) and [Khamti notes](https://www.unicode.org/L2/L2020/20162-notes-khamti.pdf). The new Wancho, Tangsa and Toto views need independent review of vowel quality and tone. Script adoption and the continuance of a spoken language are separate questions.

**Beyond the codes.** [Kodava Lipi](https://www.omniglot.com/writing/kodavalipi.htm) and the [Tani script proposal](https://www.unicode.org/L2/L2025/25248-tani-script.pdf) both warrant work with readers. The Kodava draft is included with a private label, independent of the external tag table. A proposal alone cannot establish present-day adoption.

## Files and reproducibility

The Census source table retains each residual “Others” row for reconciliation. All named returns and residuals sum exactly to their respective 121 group totals, which together account for 1,208,979,435 people. The remainder of the national total is outside these named groups. Spellings from official tables are kept close to the source with capitalisation and spacing normalised.

The CIIL snapshot preserves numbered records, zones, edition labels and ISBNs. Its 126 ISBN-13 check digits have been verified. The planned item lacks an ISBN. No access to restricted or private community material is required for this register.

Use the project root to run the following commands.

```sh
python source/coverage.py
node source/verify_directory.js
```

To refresh the underlying extracts, first obtain the three CLDF files from [Glottolog CLDF](https://github.com/glottolog/glottolog-cldf/tree/master/cldf) and the [LangTags snapshot](https://github.com/sillsdev/libpalaso/blob/master/SIL.WritingSystems/Resources/langtags.json) dated 9 June 2026. The bundled snapshot records the exact input SHA-256 digests. Run `python source/snapshot.py DIRECTORY` where the directory contains languages.csv, codes.csv, values.csv and langtags.json. The offline build uses the bundled snapshot by default. Review counts, aliases and links before using a later release.

| File | Contents |
| --- | --- |
| [India-SPPEL.csv](../India-SPPEL.csv) | All 117 first-phase entries |
| [India-Non-Scheduled.csv](../India-Non-Scheduled.csv) | All 99 non-scheduled Census groups |
| [Census-Groups.csv](Census-Groups.csv) and [Census-Mother-Tongues.csv](Census-Mother-Tongues.csv) | The two Census levels |
| [India-Languages.csv](../India-Languages.csv) | All 557 combined research records |
| [Review.csv](Review.csv) | The 45 starter records and review questions |
| [CIIL-Primers.csv](CIIL-Primers.csv) and [CIIL-Archive.csv](CIIL-Archive.csv) | Learning materials and archive list |
| [Scripts.csv](Scripts.csv) and [Script-links.csv](Script-links.csv) | Inventory and underlying script associations |

## Credits

Glottolog 5.4 by Harald Hammarström, Robert Forkel, Martin Haspelmath and Sebastian Bank, 2026. Leipzig, Max Planck Institute for Evolutionary Anthropology. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This project extracted, regrouped, annotated and joined the India records. SIL LangTags © SIL International is included under its [MIT licence](SIL-LangTags-LICENSE.txt). Census figures are from the Office of the Registrar General & Census Commissioner, India. SPPEL and CIIL data are from the Ministry of Tribal Affairs statement linked above. Neither the data providers nor communities have endorsed the mappings.

The original native sample fonts in `native` retain their Noto names, copyrights and SIL Open Font License metadata. The directory includes their credits. See the [font licence](../OFL.txt) and [project notes](../README.md).
