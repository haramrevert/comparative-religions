# Methodology

This page explains what counts as a parallel, how entries are graded, how the
chronology works, and the limits of the catalogue. It is written by hand. Everything
else under `docs/` is generated from `data/`.

## What is catalogued

An entry is a passage of the Quran that agrees with an identifiable earlier text or
tradition closely enough that a reader of both would recognise the connection. That
covers retold stories, quoted or near-quoted sayings, shared legal rules, and the
Quran's direct engagement with Jewish or Christian doctrine.

Generic monotheistic language ("God is merciful", "God created the heavens and the
earth") is **not** catalogued unless something specific links it to a particular
earlier text.

## Parallel types

| Type | Meaning | Example |
|---|---|---|
| `explicit_citation` | The Quran itself says "We wrote / prescribed in the Torah / Psalms / Gospel …" and the cited wording is found there. | 21:105 → Psalm 37:29; 5:45 → Exodus 21:23-25 |
| `close_wording` | A phrase, list or formula reproduced nearly word for word. | 2:61 cucumbers, garlic, onions → Numbers 11:5 |
| `narrative` | A story retold, often recast, abridged or merged with another story. | Surah 12 → Genesis 37-50 |
| `extra_biblical` | The Quran agrees with *post-biblical* Jewish or Christian lore against or beyond the Bible. These are the most diagnostic entries, because they show the Quran's material came through living oral and exegetical tradition rather than directly from scripture. | 21:58 the largest idol spared → Genesis Rabbah 38:13; 3:49 clay birds → Infancy Gospel of Thomas |
| `legal` | The same rule or legal reasoning. | 2:187 white and black thread → Mishnah Berakhot 1:2 |
| `motif` | A shared image or theme without a clear textual link. | Scales of judgment |
| `polemic` | The Quran answers, corrects or rejects an earlier text or doctrine. | 50:38 "no weariness touched Us" vs. the Sabbath rest |

## Confidence grades

* **high**: the agreement is specific and distinctive, and the identification is
  standard in the scholarly literature (Geiger, Speyer, Reynolds …).
* **medium**: real agreement, but the shared element is generic enough to arise
  independently, *or* the earlier source's date or route of transmission is
  uncertain.
* **low**: suggestive only, proposed by some scholars and contested by others.
  Kept so that common claims can be checked, not because they are established.

A high grade means "this Quranic passage is clearly related to this tradition". It
does **not** mean "the Quran copied this particular manuscript". The Quran's
material almost certainly reached it orally, through Jewish, Christian and Arab
preaching, liturgy and storytelling. The quoted text is the best surviving witness
of that tradition.

## Dating of sources and the direction of influence

Each earlier corpus in [`data/corpora.yaml`](../data/corpora.yaml) carries a dating
and a `pre_islamic` flag:

* `yes`: clearly earlier than the Quran (Bible, Mishnah, Bavli, Genesis Rabbah,
  Protoevangelium, Infancy Thomas, Jacob of Serugh …).
* `disputed`: date contested, or a late redaction of earlier material (Midrash
  Tanhuma, Targum Sheni …).
* `no`: written after the Quran. **Pirkei de-Rabbi Eliezer** (8th-9th c.) is the
  main case. It shares many stories with the Quran (the lowing calf, the raven,
  Pharaoh's repentance), but it was written in the Islamic world and sometimes
  reflects Islamic material. It is cited, flagged ⚠️, as evidence of a shared
  tradition, never as a proven source.

Individual quotations can also carry a `date_note` (for example Pseudo-Matthew, a
Latin text roughly contemporary with Muhammad, or the Syriac Alexander Legend,
dated c. 630 by many scholars).

## Chronology

The Quran is not arranged in the order it was proclaimed. Two orderings of the 114
surahs are given for every entry:

* **Nöldeke** (Theodor Nöldeke, *Geschichte des Qorāns*, 1860; 2nd ed. with
  Schwally, 1909). The standard Western critical order, in four periods: Early,
  Middle and Late Meccan (48 + 21 + 21 surahs) and Medinan (24). This is the
  default ordering of the [chronological list](chronological-noldeke.md).
* **Egyptian standard**. The traditional Muslim order printed in the 1924 Cairo
  (King Fuʾād) edition, based on early lists of the sequence of revelation. See the
  [Egyptian-order list](chronological-egyptian.md).

Both orders were checked against two independent sources (the `quran-meta`
package and the surah table on Wikipedia), and the build script validates
that each is a permutation of 1-114.

**Caveats.** Both are orderings of *whole surahs*. Many surahs are composite, with
verses from different periods (e.g. 73:20, the Medinan endings of several Meccan
surahs), and individual verses can be older or younger than their surah's rank
suggests. Within a surah, entries are listed in verse order. Modern scholarship
(Neuwirth, Sinai, Sadeghi's stylometry) refines but broadly supports Nöldeke's
four-period division. Treat the rank as relative and approximate.

## Texts

<a id="texts"></a>

* **Quran.** Arabic Uthmani text from the Noble Qurʾān Encyclopedia
  (quranenc.com) and the Saheeh International English translation, both via the
  [`quran-json`](https://github.com/risan/quran-json) package (CC BY-SA 4.0). Only
  the cited verses are cached, in `data/texts/quran.json`. Links go to
  [quran.com](https://quran.com), where other translations can be selected.
* **Bible.** World English Bible (public domain), via the
  [`world-english-bible`](https://www.npmjs.com/package/world-english-bible)
  package, cached in `data/texts/bible_web.json`. Links go to Bible Gateway (WEB).
  Verse numbering follows English Bibles. Hebrew numbering can differ by one in
  some chapters (e.g. Jonah 1:17 = Hebrew 2:1).
* **Rabbinic texts.** Quoted from Sefaria's English translations (William Davidson
  Talmud / Koren-Steinsaltz; Sefaria Midrash Rabbah 2022; Friedlander's 1916 Pirkei
  de-Rabbi Eliezer; Berman's Tanhuma), with links to the passage on Sefaria.
* **Christian apocrypha.** *Ante-Nicene Fathers* vol. 8 (1886, public domain), linked
  on New Advent.

### Quote kinds

Every non-Bible quotation is labelled:

* `verbatim`: checked word for word against the linked translation.
* `excerpt`: verbatim phrases, with ellipses or a short bracketed gloss.
* `paraphrase`: a faithful summary of a passage not yet checked word for word
  against a translation, or one with no freely available translation. These are
  the first candidates for upgrading in later passes.

## Scholarship

The main reference works are listed in the [bibliography](bibliography.md). In
brief:

* **Geiger (1833)** and **Speyer (1931)**: the classic catalogues of Jewish and
  biblical material in the Quran. Speyer remains the most complete.
* **Tisdall (1905)**: an English catalogue of sources. It is missionary polemic and
  sometimes overclaims, so it is cited only alongside other scholarship.
* **Reynolds (2010, 2018)**: verse-by-verse commentary on the Quran's biblical
  subtext, emphasising Christian (especially Syriac) homiletic sources.
* **Witztum (2011)**: the Syriac milieu of the Quranic narratives.
* **Zellentin (2013)**: the Quran's legal culture compared with the Didascalia and
  late-antique Jewish-Christian law.
* **Van Bladel (2008), Tesei (2023)**: Dhu l-Qarnayn and the Syriac Alexander Legend.
* **Griffith (2008)**: the Sleepers of the Cave.
* **Shoemaker (2003), Mourad (2008)**: Mary and the nativity.

## Roadmap

<a id="roadmap"></a>

This first tranche covers the major narrative cycles and the best-known legal and
verbal parallels. Planned next passes:

1. **Fill the remaining narrative allusions**: Hud/Salih/Shuʿayb (Arabian, with
   Jethro/Midian links), Lot in 7/15/26/27/29/54, Noah in 7/23/26/54, the Moses
   cycle in 10/17/23/40/43/44, David and Solomon in 34, Jesus in 43 and 57.
2. **Eschatology and paradise** in detail (Syriac Ephrem's *Hymns on Paradise*,
   Apocalypse of Paul, Zoroastrian parallels with post-Quranic Pahlavi texts
   flagged).
3. **Upgrade paraphrases to verified quotations** (Life of Adam and Eve, Cave of
   Treasures, Syriac Alexander Legend, Jacob of Serugh, Targum Sheni, 4 Baruch).
4. **Parallels the Quran denies or reverses** (e.g. Jesus' crucifixion, Solomon's
   idolatry in 1 Kings 11, Aaron's guilt in the calf story), grouped as their own
   view.
5. Optional: a static site (e.g. GitHub Pages) with search and filters over
   `data/build/parallels.json`.
