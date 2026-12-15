#!/usr/bin/env python3
"""Validate the parallels database and generate the Markdown/JSON/CSV outputs.

Usage:
  python3 scripts/build.py                 # validate + regenerate docs from cached texts
  python3 scripts/build.py --refresh-texts \
      --quran-json PATH/quran-json/package/dist \
      --web-json PATH/world-english-bible/package/json
                                           # also refresh cached Quran and Bible text

The Quran and Bible quotations are never typed by hand: they are pulled from the
`quran-json` npm package (Uthmani Arabic from quranenc.com + Saheeh International
English, CC BY-SA 4.0) and the `world-english-bible` npm package (public domain),
and cached under data/texts/ for the verses this database cites.
"""
import argparse, csv, json, re, sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DOCS = ROOT / "docs"
TEXTS = DATA / "texts"

TYPES = {
    "explicit_citation": "Explicit citation (the Quran names the earlier scripture and the wording matches)",
    "close_wording": "Close wording (near-verbatim phrase or formula)",
    "narrative": "Narrative retelling (same story, recast)",
    "extra_biblical": "Extra-biblical detail (agrees with post-biblical Jewish/Christian lore rather than the Bible itself)",
    "legal": "Legal parallel (same rule or legal reasoning)",
    "motif": "Motif or imagery (shared theme or image, no clear textual link)",
    "polemic": "Polemical response (the Quran answers or rejects an earlier doctrine)",
}
CONFIDENCE = {
    "high": "Specific, distinctive agreement; recognised across the scholarly literature.",
    "medium": "Real agreement, but either generic enough to arise independently or the source's date or route of transmission is uncertain.",
    "low": "Suggestive only; proposed by some scholars and contested by others.",
}
QUOTE_KINDS = {"verbatim", "excerpt", "paraphrase"}
CONF_ORDER = {"high": 0, "medium": 1, "low": 2}

BIBLE_BOOKS = {
    "Genesis": "genesis", "Exodus": "exodus", "Leviticus": "leviticus", "Numbers": "numbers",
    "Deuteronomy": "deuteronomy", "Joshua": "joshua", "Judges": "judges", "Ruth": "ruth",
    "1 Samuel": "1samuel", "2 Samuel": "2samuel", "1 Kings": "1kings", "2 Kings": "2kings",
    "1 Chronicles": "1chronicles", "2 Chronicles": "2chronicles", "Ezra": "ezra",
    "Nehemiah": "nehemiah", "Esther": "esther", "Job": "job", "Psalm": "psalms", "Psalms": "psalms",
    "Proverbs": "proverbs", "Ecclesiastes": "ecclesiastes", "Song of Songs": "songofsolomon",
    "Isaiah": "isaiah", "Jeremiah": "jeremiah", "Lamentations": "lamentations", "Ezekiel": "ezekiel",
    "Daniel": "daniel", "Hosea": "hosea", "Joel": "joel", "Amos": "amos", "Obadiah": "obadiah",
    "Jonah": "jonah", "Micah": "micah", "Nahum": "nahum", "Habakkuk": "habakkuk",
    "Zephaniah": "zephaniah", "Haggai": "haggai", "Zechariah": "zechariah", "Malachi": "malachi",
    "Matthew": "matthew", "Mark": "mark", "Luke": "luke", "John": "john", "Acts": "acts",
    "Romans": "romans", "1 Corinthians": "1corinthians", "2 Corinthians": "2corinthians",
    "Galatians": "galatians", "Ephesians": "ephesians", "Philippians": "philippians",
    "Colossians": "colossians", "1 Thessalonians": "1thessalonians", "2 Thessalonians": "2thessalonians",
    "1 Timothy": "1timothy", "2 Timothy": "2timothy", "Titus": "titus", "Philemon": "philemon",
    "Hebrews": "hebrews", "James": "james", "1 Peter": "1peter", "2 Peter": "2peter",
    "1 John": "1john", "Jude": "jude", "Revelation": "revelation",
}
BIBLE_CORPORA = {"tanakh", "new_testament"}


# ---------------------------------------------------------------- references

def parse_quran_ref(ref):
    m = re.fullmatch(r"(\d+):(\d+)(?:-(\d+))?", str(ref).strip())
    if not m:
        raise ValueError(f"bad Quran ref {ref!r}")
    s, a, b = int(m[1]), int(m[2]), int(m[3] or m[2])
    if not (1 <= s <= 114 and a <= b):
        raise ValueError(f"bad Quran ref {ref!r}")
    return s, a, b


def parse_bible_ref(ref):
    """'Genesis 37:9', 'Exodus 21:23-25', 'Psalm 90:4' -> (book, file, chapter, v1, v2)."""
    m = re.fullmatch(r"(.+?) (\d+):(\d+)(?:-(\d+))?", ref.strip())
    if not m or m[1] not in BIBLE_BOOKS:
        raise ValueError(f"bad Bible ref {ref!r}")
    return m[1], BIBLE_BOOKS[m[1]], int(m[2]), int(m[3]), int(m[4] or m[3])


def quran_url(s, a, b):
    return f"https://quran.com/{s}/{a}" + (f"-{b}" if b != a else "")


def bible_url(ref):
    return "https://www.biblegateway.com/passage/?search=" + ref.replace(" ", "+") + "&version=WEB"


# ---------------------------------------------------------------- load

def load():
    chron = yaml.safe_load((DATA / "chronology.yaml").read_text())
    corpora = yaml.safe_load((DATA / "corpora.yaml").read_text())
    bib = yaml.safe_load((DATA / "bibliography.yaml").read_text())
    entries = []
    for f in sorted((DATA / "parallels").glob("*.yaml")):
        for e in yaml.safe_load(f.read_text()) or []:
            e["_file"] = f.name
            entries.append(e)
    return chron, corpora, bib, entries


def validate(chron, corpora, bib, entries):
    errors, ids = [], set()
    for e in entries:
        where = f"{e.get('_file')}:{e.get('id')}"
        for k in ("id", "quran", "title", "type", "confidence", "sources", "note"):
            if not e.get(k):
                errors.append(f"{where}: missing {k}")
        if e.get("id") in ids:
            errors.append(f"{where}: duplicate id")
        ids.add(e.get("id"))
        try:
            s, _, _ = parse_quran_ref(e["quran"])
            if f"{s:03d}" not in e["_file"]:
                errors.append(f"{where}: surah {s} entry in wrong file")
        except Exception as ex:  # noqa
            errors.append(f"{where}: {ex}")
        if e.get("type") not in TYPES:
            errors.append(f"{where}: unknown type {e.get('type')}")
        if e.get("confidence") not in CONFIDENCE:
            errors.append(f"{where}: unknown confidence {e.get('confidence')}")
        for b in e.get("scholarship", []):
            if b not in bib:
                errors.append(f"{where}: unknown bibliography key {b}")
        for src in e.get("sources", []):
            c = src.get("corpus")
            if c not in corpora:
                errors.append(f"{where}: unknown corpus {c}")
            if not src.get("ref"):
                errors.append(f"{where}: source without ref")
            if c in BIBLE_CORPORA:
                try:
                    parse_bible_ref(src["ref"])
                except Exception as ex:  # noqa
                    errors.append(f"{where}: {ex}")
            else:
                if not src.get("quote"):
                    errors.append(f"{where}: non-Bible source {src.get('ref')} needs a quote")
                if src.get("quote_kind") not in QUOTE_KINDS:
                    errors.append(f"{where}: {src.get('ref')} needs quote_kind in {sorted(QUOTE_KINDS)}")
    return errors


# ---------------------------------------------------------------- texts

def refresh_texts(entries, quran_dir, web_dir):
    qdata = json.loads((Path(quran_dir) / "quran_en.json").read_text())
    qmap = {(ch["id"], v["id"]): (v["text"], v["translation"]) for ch in qdata for v in ch["verses"]}
    surah_names = {ch["id"]: {"translit": ch["transliteration"], "arabic": ch["name"],
                              "english": ch["translation"], "verses": ch["total_verses"],
                              "type": ch["type"]} for ch in qdata}
    quran, bible, books = {}, {}, {}
    for e in entries:
        s, a, b = parse_quran_ref(e["quran"])
        for v in range(a, b + 1):
            ar, en = qmap[(s, v)]
            quran[f"{s}:{v}"] = {"ar": ar, "en": en}
        for src in e["sources"]:
            if src["corpus"] not in BIBLE_CORPORA:
                continue
            _, fn, ch, v1, v2 = parse_bible_ref(src["ref"])
            if fn not in books:
                parts = defaultdict(list)
                for item in json.loads((Path(web_dir) / f"{fn}.json").read_text()):
                    if item["type"] in ("paragraph text", "line text"):
                        parts[(item["chapterNumber"], item["verseNumber"])].append(item["value"])
                books[fn] = {k: re.sub(r"\s+", " ", "".join(v)).strip() for k, v in parts.items()}
            for v in range(v1, v2 + 1):
                if (ch, v) not in books[fn]:
                    raise SystemExit(f"missing Bible verse {src['ref']} ({fn} {ch}:{v})")
                bible[f"{fn} {ch}:{v}"] = books[fn][(ch, v)]
    TEXTS.mkdir(parents=True, exist_ok=True)
    (TEXTS / "quran.json").write_text(json.dumps(dict(sorted(quran.items(), key=lambda kv: tuple(map(int, kv[0].split(":"))))), ensure_ascii=False, indent=1))
    (TEXTS / "bible_web.json").write_text(json.dumps(dict(sorted(bible.items())), ensure_ascii=False, indent=1))
    (TEXTS / "surahs.json").write_text(json.dumps(surah_names, ensure_ascii=False, indent=1))


def quran_text(quran, s, a, b):
    ar = " ".join(f"{quran[f'{s}:{v}']['ar']} ﴿{v}﴾" for v in range(a, b + 1))
    en = " ".join(f"({v}) {quran[f'{s}:{v}']['en']}" for v in range(a, b + 1))
    return ar, en


def bible_text(bible, ref):
    _, fn, ch, v1, v2 = parse_bible_ref(ref)
    if v1 == v2:
        return bible[f"{fn} {ch}:{v1}"]
    return " ".join(f"({v}) {bible[f'{fn} {ch}:{v}']}" for v in range(v1, v2 + 1))


# ---------------------------------------------------------------- render

def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def md_escape(t):
    return str(t).replace("|", "\\|").replace("\n", " ")


def enrich(chron, corpora, entries, quran, bible, surahs):
    nol_list = [s for p in chron["noldeke_periods"].values() for s in p]
    nol = {s: i + 1 for i, s in enumerate(nol_list)}
    period = {s: p for p, lst in chron["noldeke_periods"].items() for s in lst}
    egy = {s: i + 1 for i, s in enumerate(chron["egyptian_order"])}
    for e in entries:
        s, a, b = parse_quran_ref(e["quran"])
        e["_s"], e["_a"], e["_b"] = s, a, b
        e["_nol"], e["_egy"], e["_period"] = nol[s], egy[s], period[s]
        e["_qurl"] = quran_url(s, a, b)
        e["_ar"], e["_en"] = quran_text(quran, s, a, b)
        for src in e["sources"]:
            if src["corpus"] in BIBLE_CORPORA:
                src.setdefault("quote", bible_text(bible, src["ref"]))
                src.setdefault("quote_kind", "verbatim")
                src.setdefault("translation", "World English Bible")
                src.setdefault("url", bible_url(src["ref"]))
    return nol, egy, period


PERIOD_NAMES = {"meccan_1": "Early Meccan", "meccan_2": "Middle Meccan",
                "meccan_3": "Late Meccan", "medinan": "Medinan"}


def surah_file(s, surahs):
    return f"{s:03d}-{slug(surahs[str(s)]['translit'])}.md"


def render_entry(e, corpora, bib, surahs, rel=""):
    s = e["_s"]
    out = [f"<a id=\"{e['id']}\"></a>", "", f"### {e['quran']} · {e['title']}", ""]
    out.append(f"**Type:** {TYPES[e['type']].split(' (')[0]} · **Confidence:** {e['confidence']} · "
               f"**Surah:** [{s} {surahs[str(s)]['translit']}]({rel}surahs/{surah_file(s, surahs)}) "
               f"(Nöldeke #{e['_nol']}, {PERIOD_NAMES[e['_period']]}; Egyptian #{e['_egy']}) · "
               f"[quran.com]({e['_qurl']})")
    out.append("")
    out.append("<table><tr><th width=\"50%\">Quran</th><th>Earlier text(s)</th></tr><tr><td valign=\"top\">")
    out.append("")
    out.append(f"<p dir=\"rtl\" lang=\"ar\">{e['_ar']}</p>")
    out.append("")
    out.append(f"> {e['_en']}")
    out.append("")
    out.append(f"<sub>Q {e['quran']}, Saheeh International</sub>")
    out.append("")
    out.append("</td><td valign=\"top\">")
    out.append("")
    for src in e["sources"]:
        c = corpora[src["corpus"]]
        kind = "" if src.get("quote_kind") == "verbatim" else f" ({src['quote_kind']})"
        link = f"[{src['ref']}]({src['url']})" if src.get("url") else src["ref"]
        flag = ""
        if c.get("pre_islamic") == "no":
            flag = " ⚠️ *post-Quranic in final form*"
        elif c.get("pre_islamic") == "disputed" or src.get("date_note"):
            flag = " ⚠️ *date disputed*"
        out.append(f"**{link}** · {c['title'].split(' (')[0]}{flag}")
        out.append("")
        out.append(f"> {src['quote']}{kind}")
        out.append("")
        meta = []
        if src.get("translation"):
            meta.append(f"tr. {src['translation']}")
        if src.get("date_note"):
            meta.append(src["date_note"])
        if meta:
            out.append(f"<sub>{'; '.join(meta)}</sub>")
            out.append("")
    out.append("</td></tr></table>")
    out.append("")
    out.append(f"**Note.** {e['note'].strip()}")
    out.append("")
    if e.get("scholarship"):
        refs = "; ".join(f"[{k}]({rel}bibliography.md#{k})" for k in e["scholarship"])
        out.append(f"**Scholarship:** {refs}")
        out.append("")
    out.append(f"<sub>id: `{e['id']}`</sub>")
    out.append("")
    return "\n".join(out)


def sort_key(order):
    return lambda e: (order(e), e["_a"], e["_b"])


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n")


def generate(chron, corpora, bib, entries, surahs):
    by_nol = sorted(entries, key=sort_key(lambda e: e["_nol"]))
    by_egy = sorted(entries, key=sort_key(lambda e: e["_egy"]))
    by_surah = defaultdict(list)
    for e in entries:
        by_surah[e["_s"]].append(e)
    legend = ("Confidence: " + " ".join(f"**{k}** = {v}" for k, v in CONFIDENCE.items()) +
              "\n\n⚠️ marks a source whose final form postdates the Quran or whose date is disputed. "
              "Such sources show a shared tradition, not necessarily a source the Quran drew on.\n")

    # --- chronological overview tables
    for name, ordered, label, key in (
        ("chronological-noldeke.md", by_nol, "Nöldeke-Schwally", "_nol"),
        ("chronological-egyptian.md", by_egy, "Egyptian standard (1924 Cairo)", "_egy"),
    ):
        lines = [f"# Parallels in chronological order: {label}", "",
                 f"All {len(entries)} catalogued parallels, earliest surah first, using the **{label}** order. "
                 f"See also the [other ordering]({'chronological-egyptian.md' if key == '_nol' else 'chronological-noldeke.md'}) "
                 "and [methodology](methodology.md#chronology) for what these orders can and cannot tell you.", "",
                 legend, ""]
        current = None
        for e in ordered:
            if key == "_nol" and e["_period"] != current:
                current = e["_period"]
                lines += ["", f"## {PERIOD_NAMES[current]} period", "",
                          "| # | Quran | Parallel | Earlier source(s) | Type | Conf. |", "|---|---|---|---|---|---|"]
            elif key == "_egy" and current is None:
                current = "x"
                lines += ["| # | Quran | Parallel | Earlier source(s) | Type | Conf. |", "|---|---|---|---|---|---|"]
            s = e["_s"]
            srcs = "; ".join(f"[{md_escape(x['ref'])}]({x['url']})" if x.get("url") else md_escape(x["ref"]) for x in e["sources"])
            lines.append(f"| {e[key]} | [{e['quran']}](surahs/{surah_file(s, surahs)}#{e['id']}) "
                         f"<sub>{surahs[str(s)]['translit']}</sub> | {md_escape(e['title'])} | {srcs} | {e['type']} | {e['confidence']} |")
        write(DOCS / name, "\n".join(lines))

    # --- per-surah pages
    idx = ["# Surah index", "",
           "All 114 surahs with both chronological ranks and the number of catalogued parallels. "
           "Surahs with no entries have simply not been worked through yet, or have no notable parallel.", "",
           "| Surah | Name | Nöldeke # | Period (Nöldeke) | Egyptian # | Parallels |", "|---|---|---|---|---|---|"]
    nol_rank = {s: i + 1 for i, s in enumerate(s for p in chron["noldeke_periods"].values() for s in p)}
    period = {s: p for p, lst in chron["noldeke_periods"].items() for s in lst}
    egy_rank = {s: i + 1 for i, s in enumerate(chron["egyptian_order"])}
    for s in sorted(nol_rank, key=lambda x: nol_rank[x]):
        info = surahs.get(str(s))
        n = len(by_surah.get(s, []))
        name = info["translit"] if info else ""
        cell = f"[{n}](surahs/{surah_file(s, surahs)})" if n else "0"
        idx.append(f"| {s} | {name} | {nol_rank[s]} | {PERIOD_NAMES[period[s]]} | {egy_rank[s]} | {cell} |")
        if n:
            items = sorted(by_surah[s], key=lambda e: (e["_a"], e["_b"]))
            page = [f"# Surah {s}: {info['translit']} ({info['arabic']}, \"{info['english']}\")", "",
                    f"Nöldeke rank **{nol_rank[s]}** ({PERIOD_NAMES[period[s]]}) · Egyptian rank **{egy_rank[s]}** · "
                    f"{info['verses']} verses · [read on quran.com](https://quran.com/{s})", "",
                    f"{n} parallel(s) catalogued. [Back to chronological list](../chronological-noldeke.md)", "",
                    "| Quran | Parallel | Sources | Conf. |", "|---|---|---|---|"]
            for e in items:
                page.append(f"| [{e['quran']}](#{e['id']}) | {md_escape(e['title'])} | "
                            f"{md_escape('; '.join(x['ref'] for x in e['sources']))} | {e['confidence']} |")
            page += ["", "---", ""]
            page += [render_entry(e, corpora, bib, surahs, rel="../") for e in items]
            write(DOCS / "surahs" / surah_file(s, surahs), "\n".join(page))
    write(DOCS / "surah-index.md", "\n".join(idx))

    # --- per-corpus pages
    by_corpus = defaultdict(list)
    for e in entries:
        for src in e["sources"]:
            by_corpus[src["corpus"]].append((e, src))
    cidx = ["# Source index", "", "Parallels grouped by the earlier corpus they point to.", "",
            "| Corpus | Dating | Predates Quran? | Parallels |", "|---|---|---|---|"]
    for cid, c in corpora.items():
        items = by_corpus.get(cid, [])
        cell = f"[{len(items)}](sources/{cid}.md)" if items else "0"
        cidx.append(f"| {c['title']} | {c['dating']} | {c['pre_islamic']} | {cell} |")
        if not items:
            continue
        page = [f"# {c['title']}", "", f"**Dating:** {c['dating']} · **Predates the Quran:** {c['pre_islamic']}" +
                (f" · **Translation quoted:** {c['translation']}" if c.get("translation") else ""), "",
                "Ordered by the source's own reference. Each row links to the full entry.", "",
                "| Source ref | Quran | Parallel | Type | Conf. |", "|---|---|---|---|---|"]
        for e, src in sorted(items, key=lambda t: (t[1]["ref"], t[0]["_nol"])):
            s = e["_s"]
            page.append(f"| {md_escape(src['ref'])} | [{e['quran']}](../surahs/{surah_file(s, surahs)}#{e['id']}) | "
                        f"{md_escape(e['title'])} | {e['type']} | {e['confidence']} |")
        write(DOCS / "sources" / f"{cid}.md", "\n".join(page))
    write(DOCS / "source-index.md", "\n".join(cidx))

    # --- bibliography
    b = ["# Bibliography", "", "Scholarship cited by entry key.", ""]
    for k, v in bib.items():
        b.append(f"<a id=\"{k}\"></a>**{k}**: {v['cite']}" + (f" [link]({v['url']})" if v.get("url") else ""))
        b.append("")
    write(DOCS / "bibliography.md", "\n".join(b))

    # --- machine-readable exports
    export = []
    for e in by_nol:
        export.append({k: v for k, v in e.items() if not k.startswith("_")} | {
            "surah": e["_s"], "ayah_start": e["_a"], "ayah_end": e["_b"],
            "noldeke_rank": e["_nol"], "noldeke_period": e["_period"], "egyptian_rank": e["_egy"],
            "quran_url": e["_qurl"], "quran_arabic": e["_ar"], "quran_english": e["_en"]})
    (DATA / "build").mkdir(exist_ok=True)
    (DATA / "build" / "parallels.json").write_text(json.dumps(export, ensure_ascii=False, indent=1) + "\n")
    with open(DATA / "build" / "parallels.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "quran", "surah", "ayah_start", "ayah_end", "noldeke_rank", "noldeke_period",
                    "egyptian_rank", "title", "type", "confidence", "source_corpora", "source_refs", "quran_url"])
        for x in export:
            w.writerow([x["id"], x["quran"], x["surah"], x["ayah_start"], x["ayah_end"], x["noldeke_rank"],
                        x["noldeke_period"], x["egyptian_rank"], x["title"], x["type"], x["confidence"],
                        " | ".join(s["corpus"] for s in x["sources"]), " | ".join(s["ref"] for s in x["sources"]),
                        x["quran_url"]])

    # --- stats for README
    stats = defaultdict(int)
    for e in entries:
        stats[e["confidence"]] += 1
    return {"total": len(entries), "surahs": len(by_surah), **stats,
            "corpora": {cid: len(v) for cid, v in by_corpus.items()}}


def update_readme(stats, corpora):
    path = ROOT / "README.md"
    text = path.read_text()
    block = [f"**{stats['total']} parallels** across **{stats['surahs']} surahs** "
             f"(confidence: {stats.get('high', 0)} high, {stats.get('medium', 0)} medium, {stats.get('low', 0)} low).", "",
             "| Earlier corpus | Times cited |", "|---|---|"]
    for cid, n in sorted(stats["corpora"].items(), key=lambda kv: -kv[1]):
        block.append(f"| [{corpora[cid]['title'].split(' (')[0]}](docs/sources/{cid}.md) | {n} |")
    new = re.sub(r"<!-- stats:start -->.*<!-- stats:end -->",
                 "<!-- stats:start -->\n" + "\n".join(block) + "\n<!-- stats:end -->", text, flags=re.S)
    path.write_text(new)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh-texts", action="store_true")
    ap.add_argument("--quran-json")
    ap.add_argument("--web-json")
    args = ap.parse_args()
    chron, corpora, bib, entries = load()
    errors = validate(chron, corpora, bib, entries)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        sys.exit(1)
    if args.refresh_texts:
        refresh_texts(entries, args.quran_json, args.web_json)
    quran = json.loads((TEXTS / "quran.json").read_text())
    bible = json.loads((TEXTS / "bible_web.json").read_text())
    surahs = json.loads((TEXTS / "surahs.json").read_text())
    missing = [e["quran"] for e in entries if any(
        f"{s}:{v}" not in quran for s, a, b in [parse_quran_ref(e["quran"])] for v in range(a, b + 1))]
    if missing:
        sys.exit(f"Quran text not cached for {missing}; run with --refresh-texts")
    enrich(chron, corpora, entries, quran, bible, surahs)
    stats = generate(chron, corpora, bib, entries, surahs)
    update_readme(stats, corpora)
    print(f"ok: {stats['total']} entries, {stats['surahs']} surahs")


if __name__ == "__main__":
    main()
