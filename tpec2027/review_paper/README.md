# Paper 1 (TPEC 2027) — Reliable, Low-Cost and 24/7 Carbon-Free Power for AI Data Centers: A Review of Flexibility Options with a Saudi Perspective

- `eef_review_tpec2027.pdf` — compiled paper (IEEE conference format, 6 pages including references; limit 6).
- `eef_review_tpec2027.tex` — source. Authors as in the companion paper: Ali Awad Ali Nasser and Mehrdad Ehsani (Texas A&M ECE).
- Diagrams are TikZ inside the `.tex`: Fig. 1 review protocol (with the supplementary search), Fig. 3 microgrid vs smart-grid supply, Fig. 4 positioning model. Tables: I supply options against the pillars; II closest studies scored on reliability, cost, hourly clean supply and grid impact.
- `make_review_figures.py` — Fig. 2 illustrative hourly mismatch; it also writes `fig_years.pdf` (references cited by year), which the paper no longer includes (its counts are in the text: 29 of 68 from 2024–2026).
- `bstctl.bib` — IEEE rule: more than six authors are shortened to the first author et al.
- References: `docs/thesis/refs.bib` (the Chapter 2 bibliography). The paper cites the 63 references of the first Chapter 2 search; Chapter 2 has since grown to 89, and BibTeX includes only the cited ones.

Build:
```bash
python3 tpec2027/review_paper/make_review_figures.py
cd tpec2027/review_paper && pdflatex eef_review_tpec2027 && bibtex eef_review_tpec2027 && pdflatex eef_review_tpec2027 && pdflatex eef_review_tpec2027
```

Every number in the paper comes from Chapter 2 (`docs/literature/chapter2_draft_v2.md`, claims checked in `chapter2_verification.md`). The paper presents no model results, so it does not overlap the companion EEF modelling paper (`tpec2027/paper/`); it defines EEF only as the gap the review identifies.
