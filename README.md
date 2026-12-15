# Quranic parallels to earlier scripture

A sourced, browsable catalogue of passages in the Quran that retell, quote, or
closely parallel texts that existed before Islam: the Hebrew Bible, the New
Testament, the Mishnah and Talmud, midrash, Jewish and Christian apocrypha, Syriac
Christian literature, and other late-antique sources.

Every entry gives the Quranic passage (Arabic + English), the earlier text with a
link, what kind of parallel it is, how confident the identification is, and the
scholarship that discusses it. The aim is accuracy, not polemic or apologetics:
strong parallels are stated plainly, weak ones are graded as weak, and sources that
are *later* than the Quran are flagged as such.

## Start here

| View | What it is |
|---|---|
| [**Chronological list (Nöldeke)**](docs/chronological-noldeke.md) | Every parallel, earliest-revealed surah first, grouped by Nöldeke's four periods. |
| [Chronological list (Egyptian standard)](docs/chronological-egyptian.md) | The same, using the traditional Muslim order printed in the 1924 Cairo edition. |
| [Surah index](docs/surah-index.md) | All 114 surahs with both chronological ranks; click through to each surah's parallels. |
| [Source index](docs/source-index.md) | Parallels grouped by earlier corpus (Torah, Gospels, Talmud, apocrypha …), with dating. |
| [Methodology](docs/methodology.md) | Parallel types, confidence grades, chronology, dating of sources, translations used. |
| [Bibliography](docs/bibliography.md) | Scholarship cited (Geiger, Speyer, Reynolds, Witztum, Zellentin, van Bladel …). |

## Current coverage

<!-- stats:start -->
**160 parallels** across **45 surahs** (confidence: 104 high, 44 medium, 12 low).

| Earlier corpus | Times cited |
|---|---|
| [Hebrew Bible](docs/sources/tanakh.md) | 173 |
| [New Testament](docs/sources/new_testament.md) | 37 |
| [Babylonian Talmud](docs/sources/bavli.md) | 17 |
| [Old Testament Pseudepigrapha](docs/sources/ot_pseudepigrapha.md) | 13 |
| [Syriac Christian literature](docs/sources/syriac_christian.md) | 9 |
| [Genesis Rabbah](docs/sources/genesis_rabbah.md) | 7 |
| [New Testament Apocrypha](docs/sources/nt_apocrypha.md) | 7 |
| [Church Fathers, creeds and their opponents](docs/sources/patristic.md) | 4 |
| [Targumim](docs/sources/targum.md) | 4 |
| [Greek & Hellenistic literature](docs/sources/greco_roman.md) | 4 |
| [Mishnah](docs/sources/mishnah.md) | 3 |
| [Pirkei de-Rabbi Eliezer](docs/sources/pirkei_de_rabbi_eliezer.md) | 3 |
| [Midrash Tanhuma](docs/sources/tanhuma.md) | 2 |
| [Gnostic & heterodox Christian texts](docs/sources/gnostic.md) | 1 |
| [Deuterocanonical books / Apocrypha](docs/sources/deuterocanon.md) | 1 |
| [Mesopotamian literature](docs/sources/mesopotamian.md) | 1 |
<!-- stats:end -->

This is a working catalogue. It already covers the major narrative cycles (Adam
and Iblis, Noah, Abraham, Joseph, Moses and Israel, David and Solomon, Jonah,
Zechariah, Mary and Jesus, the Sleepers of the Cave, Dhu l-Qarnayn) and the best-known
legal and verbal parallels. See [the roadmap](docs/methodology.md#roadmap) for what
is still to come.

## Data

The source of truth is YAML, one file per surah, in [`data/parallels/`](data/parallels/).
Everything under `docs/` and `data/build/` is generated:

```bash
pip install pyyaml
python3 scripts/build.py          # validate + regenerate docs, JSON and CSV
```

* [`data/build/parallels.json`](data/build/parallels.json) – full export with Quran text and chronology fields
* [`data/build/parallels.csv`](data/build/parallels.csv) – one row per parallel, for spreadsheets
* [`data/chronology.yaml`](data/chronology.yaml) – Nöldeke and Egyptian orders
* [`data/corpora.yaml`](data/corpora.yaml) – earlier corpora with dating and a "predates the Quran?" flag

Quran and Bible text is never typed by hand: `--refresh-texts` pulls it from the
[`quran-json`](https://www.npmjs.com/package/quran-json) and
[`world-english-bible`](https://www.npmjs.com/package/world-english-bible) packages
into `data/texts/`. See [Methodology § Texts](docs/methodology.md#texts) for licences.

## Contributing an entry

Copy an existing entry in the right `data/parallels/sNNN.yaml`, fill in the fields,
and run the build. It refuses entries with an unknown corpus, type, confidence or
bibliography key, and any non-Bible source without a quote and `quote_kind`.

## Licences of quoted texts

Quran Arabic text and the Saheeh International translation come from `quran-json`
(CC BY-SA 4.0). The World English Bible is public domain. Sefaria translations are
used under their respective licences (mostly CC BY / CC BY-NC) as short quotations
with links. *Ante-Nicene Fathers* is public domain. The repository has no licence of
its own yet.
