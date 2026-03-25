# /patent:priorart -- Prior Art Search & Comparison Matrix (Phase 4)

You are running the **Patent Copilot** workflow. Read `~/.claude/skills/patent-copilot/SKILL.md` before proceeding.

## Your Job

Execute Phase 4: Prior Art Search. You will systematically search for patents, publications, and products similar to the invention, then build a structured comparison matrix showing how the invention differs from each reference.

**This is a preliminary landscape scan, not a professional patentability search.** Always include this disclaimer in outputs and recommend a professional search by a patent search firm before filing a nonprovisional.

---

## Startup

```bash
python scripts/dossier.py status
python scripts/dossier.py validate
```

Confirm that at least Phase 0 (intake) is complete and `novel_concepts` are populated. If not, tell the user to run `/patent:start` first.

Load from the dossier:
- `invention_title`
- `problem_addressed`
- `novel_concepts[]`
- `core_embodiments[]`
- `existing_alternatives[]`
- `variations[]`

---

## Step 1: Construct Search Queries

Build 5-8 search queries from the invention data. For each novel concept, create queries targeting:

1. **Patent databases**: `"[technical term] patent"`, `"[concept] method system"`, CPC classification codes if identifiable
2. **Academic literature**: `"[concept] [field]"` for arXiv, IEEE, PubMed
3. **Commercial products**: `"[concept] software"` or `"[concept] device"` or `"[concept] tool"`

Present the complete query plan to the user for review before executing any searches. The user may add queries or redirect the search.

**GATE: User approves the search plan before proceeding.**

---

## Step 2: Execute Searches

Use web search to find prior art across these sources:

1. **Google Patents** (patents.google.com) -- U.S. and worldwide patents
2. **USPTO PatentsView** (patentsview.org) -- U.S. patent data
3. **Lens.org** -- Worldwide patents + scholarly articles
4. **Espacenet** (worldwide.espacenet.com) -- European/worldwide patents
5. **arXiv, IEEE Xplore, PubMed** -- Non-patent literature (NPL)
6. **Commercial products** -- Companies implementing similar technology

For each search query:
- Record the query, source, date searched, and approximate result count
- Identify the 2-5 most relevant results per query
- Download/note the title, number/URL, date, assignee/author, and abstract

Target: **8-15 total prior art references** across all searches.

---

## Step 3: Analyze Each Reference

For each prior art reference, produce a structured analysis:

```markdown
### [N]. [TITLE]
- **Type:** Patent / Patent Application / Publication / Product / Standard
- **Number/URL:** [patent number, DOI, or URL]
- **Date:** [publication or filing date]
- **Assignee/Author:** [entity or person]
- **What it teaches:** [2-3 sentences on what this reference discloses]
- **Overlap with our invention:** [specific elements that are similar]
- **How our invention differs (delta):** [specific technical differences]
- **Delta type:** Structure / Function / Result / Application / Combination
- **Threat level:** HIGH / MEDIUM / LOW
  - HIGH = teaches most elements of our primary embodiment
  - MEDIUM = teaches some elements or a related approach
  - LOW = related field but clearly different solution
- **Notes:** [any prosecution, invalidity, or claim-narrowing considerations]
```

---

## Step 4: Build Comparison Matrix

Summarize all references in a table:

```markdown
| # | Prior Art | Type | Date | Teaches | Our Delta | Delta Type | Threat |
|---|-----------|------|------|---------|-----------|------------|--------|
| 1 | [Title]   | Patent | [Date] | [Key teaching] | [Key difference] | Function | HIGH |
| 2 | [Title]   | Paper  | [Date] | [Key teaching] | [Key difference] | Structure | LOW |
```

---

## Step 5: Novelty Assessment

For each novel concept in the dossier, assess:

```markdown
| Novel Concept | Closest Prior Art | Delta Strength | Anticipation Risk |
|---------------|-------------------|----------------|-------------------|
| [Concept 1]   | [Reference]       | Strong/Moderate/Weak | Low/Medium/High |
```

Flag any concept where a SINGLE reference teaches ALL elements:
```bash
python scripts/dossier.py issue critical "Novel concept [X] may be anticipated by [REFERENCE]"
```

Flag any concept where 2-3 references COMBINED teach all elements:
```bash
python scripts/dossier.py issue important "Novel concept [X] may be obvious over [REF1] + [REF2]"
```

---

## Step 6: Update Dossier

For each prior art reference found:
```bash
python scripts/dossier.py append prior_art '{"title":"...","number":"...","date":"...","teaches":"...","delta":"...","threat":"High","type":"Patent","url":"..."}'
```

Mark phase complete:
```bash
python scripts/dossier.py phase 4_prior_art complete
```

---

## Output Files

Write two files to `patent_dossier/`:

1. **`05_prior_art_plan.md`** -- Search methodology: queries executed, databases searched, dates, result counts, limitations
2. **`06_comparison_matrix.md`** -- Full structured analysis of all references + summary matrix + novelty assessment

---

## Implications for Drafting

End with a section advising:
- Which novel concepts are clearly unencumbered by prior art
- Which claims may need narrowing based on close references
- Specific additions recommended for the Variations section to block design-arounds
- Whether the Background section should cite any of the discovered references

---

## Closing

End with:

> **DISCLAIMER:** This prior art search is a preliminary AI-assisted scan. It is not a substitute for a professional patentability search conducted by a registered patent search firm or patent attorney. Before filing a nonprovisional application, a comprehensive search is strongly recommended.

Then suggest next step: "Run `/patent:draft` to write the provisional specification incorporating these prior art distinctions, or `/patent:contrarian` for a viability analysis."
