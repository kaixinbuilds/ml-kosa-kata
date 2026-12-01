#!/usr/bin/env python3
"""Catalogue the KOSA KATA and PERIBAHASA boxes in the CPDD ML teacher guides (2021 syllabus).

Usage:  python3 tools/extract_cpdd.py "<.../_Markdown/ML/Teachers Guidebook>"

Structure follows Vocab Summit (btvssclunit/VocabSummit):
    course -> level -> unit -> component (lesson section) -> word
Writes data/<course>.json (g1, g2, g3, hml) and keeps data/id_registry.json so a word
keeps its ID across rebuilds. IDs are keyed course|level|unit|component|word, like Vocab Summit.
Anything the script can't place (unit or section) is filed under "Tidak berlabel".
"""
import json, re, sys, unicodedata
from collections import OrderedDict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
COURSES = OrderedDict([("G1", "g1"), ("G2", "g2"), ("G3", "g3"), ("HML", "hml")])
COURSE_NAMES = {"G1": "Bahasa Melayu G1 (Normal Teknikal)", "G2": "Bahasa Melayu G2 (Normal Akademik)",
                "G3": "Bahasa Melayu G3 (Ekspres)", "HML": "Bahasa Melayu Tinggi (HML)"}
UNLABELLED = "Tidak berlabel"

SECTION = re.compile(r"\b(KOSA KATA|PERIBAHASA)\b")
STOP = re.compile(r"\b[A-Z][A-Z\-]{2,}(?:\s+[A-Z][A-Z\-]{1,})+\b|\bBAHAN-BAHAN\b|\bSASTERA\b|\bTATABAHASA\b")
BULLET = re.compile(r"[●•▪◦]")
JUNK = re.compile(r"buku teks|buku aktiviti|\bhlm\b|^(minta|ajak|tandakan|jemput|dapatkan|bimbing|beberapa|guru|pelajar)\b", re.I)


def tidy(s):
    s = unicodedata.normalize("NFKC", s).replace("­", "")
    return re.sub(r"\s+", " ", s).strip()


def book_of(name, level):
    for ab in ("1A", "1B", "2A", "2B"):
        if re.search(rf"(?<![0-9]){ab[0]}\s?{ab[1]}(?![a-z])", name):
            return ab
    return str(level)


def unit_titles(lines):
    titles = {}
    for n, l in enumerate(lines[:220]):
        m = re.match(r"\s*\d+\.\s+Unit\s+(\d)\s*:\s*(.+?)\s*\d*\s*$", l)
        if m:
            t = tidy(m.group(2))
            nxt = tidy(lines[n + 1]) if n + 1 < len(lines) else ""
            if t.endswith((",", ";")) and nxt and not re.match(r"^\d+\.", nxt):
                t += " " + re.sub(r"\s*\d+$", "", nxt)
            titles[int(m.group(1))] = t.strip(" .,;")
    return titles


def unit_heading(l):
    s = l.strip()
    m = re.match(r"^(?:\d+\.\s*)?UNIT\s+(\d)\b", s)
    if m and len(s) < 90:
        return int(m.group(1))
    m = re.match(r"^Unit\s+(\d)$", s)
    return int(m.group(1)) if m else None


def section_heading(l, nxt=""):
    s = tidy(l)
    if re.match(r"^PEMBUKA BICARA\b", s, re.I):
        return "Pembuka Bicara"
    m = re.match(r"^BAHAGIAN\s+(\d)\s*[:.]?\s*(.*)$", s, re.I)
    if m and len(s) < 70 and (":" in s or not m.group(2) or m.group(2)[0].isupper()):
        title = re.sub(r"^BAHAGIAN\s+\d\s*:\s*", "", m.group(2), flags=re.I)
        nxt = tidy(nxt)
        if title and not title.endswith(("?", "!", ".")) and nxt and len(nxt.split()) <= 3 \
                and not re.match(r"^(FUNGSI|HASIL|\d)", nxt):
            title += " " + nxt
        title = re.sub(r"\s*\d+\s*masa$|\s+\d+\s*[–-]?\s*$", "", title, flags=re.I).strip(" :?-–")
        title = re.sub(r"(\w)-\s+(\w)", r"\1-\2", title)
        title = re.sub(r"\s+\d+(\s*[–-].*)?$", "", title).strip(" :-–")
        title = title.title() if title.isupper() else title
        return f"Bahagian {m.group(1)}" + (f": {title}" if title else "")
    return None


def pages_near(lines, i):
    """Buku Teks pages listed in the lesson's BAHAN-BAHAN, searching back from the box."""
    for j in range(i, max(i - 30, -1), -1):
        if re.match(r"^\s*(HASIL|FUNGSI BAHASA)\b", lines[j]):
            break
        m = re.search(r"Buku Teks\s*[:\-–]?\s*hlm\.?\s*([0-9][0-9\s\-–&,dan]*)", lines[j])
        if m:
            p = re.sub(r"\s*dan\s*", " & ", m.group(1))
            p = re.sub(r"\s*[-–]\s*", "–", p).strip(" ,&")
            return p
    return None


def grammar_near(lines, i):
    for j in range(i, max(i - 15, -1), -1):
        m = re.match(r"^MAHIR BAHASA\s+(.+)$", lines[j].strip())
        if m:
            return tidy(m.group(1))
    return None


def split_items(text, kind):
    text = tidy(text)
    text = re.sub(r"(\w)-\s+(\w)", r"\1-\2", text)
    if kind == "kata":
        text = re.sub(r"(\w)\s+-\s*(\w)", r"\1-\2", text)
        parts = re.split(r"[,;]", text)
    elif BULLET.search(text):
        parts = BULLET.split(text)
    else:
        parts = re.split(r"\s*/\s*|(?<=[a-z])\s+(?=(?:Seperti|Bagai|Banyak|Bulat)\s)", text)
    out = []
    for p in parts:
        p = re.sub(r"^\d+\.\s*", "", p.strip(" .:;,·\t"))
        p = re.sub(r"^(Tiada|Peribahasa\s*[–-])\s*", "", p)
        p = re.sub(r"^(?:[A-Z]{3,}\s+)+(?=[a-z])", "", p)       # "PENTING demokrasi"
        p = re.sub(r"[;,]?\s+dan$", "", p).strip(" .:;,-–")
        p = re.sub(r"\s*\((?:[^)]*[A-Za-z][^)]*)\)$", lambda m: m.group(0) if kind == "kata" else "", p)
        if not p or len(p) > 95 or not re.search(r"[a-z]", p) or JUNK.search(p):
            continue
        if kind == "kata" and len(p.split()) > 5:
            continue
        out.append(p)
    return out


def boxes(lines):
    i = 0
    while i < len(lines):
        l = lines[i]
        if SECTION.search(l):
            buf, j = [l], i + 1
            while j < len(lines) and lines[j].strip() and len(buf) < 6:
                nxt = lines[j]
                if re.match(r"^\s*[A-Z][A-Z\- ]{4,}$", nxt) or unit_heading(nxt):
                    break
                buf.append(nxt)
                j += 1
            joined = " ".join(buf)
            ms = list(SECTION.finditer(joined))
            for k, m in enumerate(ms):
                end = ms[k + 1].start() if k + 1 < len(ms) else len(joined)
                body = joined[m.end():end]
                stop = STOP.search(body)
                if stop:
                    body = body[:stop.start()]
                yield i, ("kata" if m.group(1) == "KOSA KATA" else "peribahasa"), body
            i = j
        else:
            i += 1


def key(s):
    return re.sub(r"[^a-z0-9]+", " ", tidy(s).lower()).strip()


def main(src):
    src = Path(src)
    reg_path = DATA / "id_registry.json"
    registry = json.loads(reg_path.read_text(encoding="utf-8")) if reg_path.exists() else {}
    counters = {}
    for v in registry.values():
        pre, n = v.rsplit("-", 1)
        counters[pre] = max(counters.get(pre, 0), int(n))
    DATA.mkdir(exist_ok=True)
    summary = []

    for course, slug in COURSES.items():
        rows = []
        for f in sorted((src / course).glob("M[1-4]_*.md")):
            if f.name.startswith("._") or "SOW" in f.name:
                continue
            level = int(f.name[1])
            book = book_of(f.name, level)
            lines = f.read_text(encoding="utf-8", errors="replace").split("\n")
            titles = unit_titles(lines)
            unit_at, sect_at, unit, sect = {}, {}, None, None
            for n, l in enumerate(lines):
                u = unit_heading(l)
                if u:
                    unit, sect = u, None
                s = section_heading(l, lines[n + 1] if n + 1 < len(lines) else "")
                if s and unit:
                    sect = s
                unit_at[n], sect_at[n] = unit, sect
            guide = tidy(re.sub(r"\.(pdf|docx)", "", f.stem.split("_", 1)[1]).replace("_", " "))
            if not guide.lower().startswith("panduan guru"):
                guide = "Panduan Guru " + re.sub(r"\s*Panduan Guru\s*", " ", guide).strip()
            for n, kind, body in boxes(lines):
                for item in split_items(body, kind):
                    rows.append(dict(w=item, kind=kind, level=level, book=book, unit=unit_at[n],
                                     title=titles.get(unit_at[n]), sect=sect_at[n],
                                     pages=pages_near(lines, n), grammar=grammar_near(lines, n),
                                     guide=guide, line=n + 1))

        # Drop unlabelled duplicates of a word already placed in the same book.
        placed = {(r["book"], key(r["w"])) for r in rows if r["unit"]}
        rows = [r for r in rows if r["unit"] or (r["book"], key(r["w"])) not in placed]

        tree = OrderedDict()
        seen = set()
        for r in sorted(rows, key=lambda r: (r["level"], r["book"], r["unit"] or 99, r["line"])):
            comp = r["sect"] or UNLABELLED
            dedupe = (r["level"], r["unit"], comp, key(r["w"]))
            if dedupe in seen:
                continue
            seen.add(dedupe)
            ukey = (r["level"], r["unit"])
            unit = tree.setdefault(ukey, {
                "unit": f"Unit {r['unit']}" if r["unit"] else UNLABELLED,
                "buku": r["book"], "tajuk": r["title"], "components": OrderedDict()})
            c = unit["components"].setdefault(comp, {"component": comp, "hlm": r["pages"],
                                                     "mahir_bahasa": r["grammar"], "words": []})
            c["hlm"] = c["hlm"] or r["pages"]
            c["mahir_bahasa"] = c["mahir_bahasa"] or r["grammar"]
            rk = f"{slug}|M{r['level']}|{unit['unit']}|{comp}|{key(r['w'])}"
            if rk not in registry:
                pre = f"ML-{course}"
                counters[pre] = counters.get(pre, 0) + 1
                registry[rk] = f"{pre}-{counters[pre]:04d}"
            jenis = "peribahasa" if r["kind"] == "peribahasa" else ("frasa" if " " in r["w"] else "kata")
            c["words"].append({"id": registry[rk], "w": r["w"], "jenis": jenis,
                               "sumber": f"{r['guide']}, baris {r['line']}"})

        levels = OrderedDict()
        for (lv, _), u in tree.items():
            u["components"] = list(u["components"].values())
            levels.setdefault(lv, []).append(u)
        out = {"meta": {"course": course, "courseName": COURSE_NAMES[course],
                        "source": "CPDD Panduan Guru JATi (Sukatan Pelajaran 2021), kotak Kosa Kata dan Peribahasa",
                        "generated": date.today().isoformat(),
                        "wordCount": sum(len(c["words"]) for u in tree.values() for c in u["components"]),
                        "schemaVersion": 1},
               "levels": [{"level": f"Menengah {lv}", "units": us} for lv, us in levels.items()]}
        (DATA / f"{slug}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        nu = sum(1 for r in rows if not r["unit"])
        ns = sum(1 for r in rows if not r["sect"])
        summary.append(f"{course}: {out['meta']['wordCount']} entries; no unit {nu}; no section {ns}")

    reg_path.write_text(json.dumps(dict(sorted(registry.items())), ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print("\n".join(summary))


if __name__ == "__main__":
    main(sys.argv[1])
