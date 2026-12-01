# Lumbung Kata · ML vocabulary catalogue

**Live:** <https://kaixinbuilds.github.io/ml-kosa-kata/>

A catalogue of the vocabulary and peribahasa taught in Bahasa Melayu at Bukit View Secondary School,
Sec 1 to 4, for G1, G2, G3 and HML, under the 2021 syllabus (JATi). For each word it records the course, level, unit and
lesson section where it is taught, with the textbook pages and the grammar focus (Mahir Bahasa) for that section.

The structure follows the CL unit's [Vocab Summit](https://btvssclunit.github.io/VocabSummit/):
course → level → unit → component (lesson section) → word, with stable word IDs.

## Views
- **Ikut Unit**: browse by course, level, unit and section. Search and filter by course, level and type.
- **Indeks A–Z**: every word with every place it is taught, so you can see where it first appears and where it comes back.
- Click a word for its full list of places and sources. Filtered results download as CSV or print.

## Data
| File | What |
|---|---|
| `data/g1.json` `g2.json` `g3.json` `hml.json` | one file per course: `levels[] → units[] → components[] → words[]` |
| `data/id_registry.json` | stable IDs, keyed `course|level|unit|component|word`. Always commit with the JSON. |
| `tools/extract_cpdd.py` | rebuilds the data from the Markdown copies of the CPDD teacher guides |

Source: the KOSA KATA and PERIBAHASA boxes in the CPDD *Panduan Guru JATi* (M1–M4; M4 covers Units 1–3 only).
Words are kept as spelled in the guides. Anything the script cannot place goes under **Tidak berlabel** (unlabelled).

Rebuild (the guides are on the department drive, not in this repo):

```
python3 tools/extract_cpdd.py "<.../CPDD Resources (2021 Syllabus) - Evergreen/_Markdown/ML/Teachers Guidebook>"
```

Static site, no build step, no student data. Preview locally with `python3 -m http.server`.

## English drafts (1 Dec 2026)

The BM–English view shows an English gloss for 2,639 of the 2,696 entries. These were machine-translated and are to be checked by the ML team; garbled or cut-off entries are left blank. They live in `tools/en_draft.json`; after rebuilding the data, run `python3 tools/apply_en.py`.
