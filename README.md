# Patent-It-Claude

**Turn any invention into a USPTO-ready provisional patent filing -- from your terminal.**

Patent-It-Claude is an open-source add-on for [Claude Code](https://claude.ai/code) that transforms the AI into a structured patent drafting assistant. It walks you through a 10-phase workflow -- from initial invention interview through prior art analysis, specification drafting, adversarial review, and final filing packet assembly -- producing real, uploadable documents for [Patent Center](https://patentcenter.uspto.gov).

No attorney fees. No SaaS subscription. Just you, your invention, and Claude.

---

## What It Does

```
  You: /patent:start
Claude: Let me interview you about your invention...

  You: /patent:priorart
Claude: I found 12 similar patents. Here's how yours differs from each...

  You: /patent:draft
Claude: Here's your 14-page provisional specification with all required sections...

  You: /patent:contrarian
Claude: Playing devil's advocate -- here are 6 ways this patent could fail,
        and specific mitigations for each...

  You: /patent:expand
Claude: I generated 8 adjacent patentable ideas from your core invention
        using TRIZ and analogical transfer...

  You: /patent:forms
Claude: SB/16 cover sheet generated. All 15 fields auto-filled from your dossier.

  You: /patent:check
Claude: Filing packet complete. Specification PDF, claims, abstract, cover sheet --
        all formatted to USPTO requirements. Ready to upload.
```

---

## The 9 Commands

| Command | What It Does |
|---------|-------------|
| `/patent:start` | Interviews you about your invention -- inventors, entity status, disclosures, employer flags. Builds the dossier. |
| `/patent:priorart` | Searches Google Patents, USPTO, Lens.org, arXiv for similar work. Builds a comparison matrix with threat levels. |
| `/patent:draft` | Writes the full provisional specification -- FIELD through DETAILED DESCRIPTION, with all USPTO-required sections. |
| `/patent:review` | Enablement review (can a skilled person build this from your spec?) + 13-vector red-team attack on the draft. |
| `/patent:contrarian` | Devil's advocate: attacks your patent on 101/102/103/112, commercial value, enforceability, and design-around risk. Each attack paired with a specific mitigation. Produces an overall strength scorecard. |
| `/patent:expand` | Generates 5-10 adjacent patentable ideas using TRIZ inventive principles, analogical transfer, domain substitution, and constraint inversion. Turns one patent into a portfolio strategy. |
| `/patent:check` | Final filing checklist -- assembles the complete USPTO packet, verifies consistency across all documents. |
| `/patent:forms` | Auto-fills USPTO Form SB/16 (provisional cover sheet) from dossier data. Outputs a ready-to-upload PDF. |
| `/patent:upload` | Step-by-step guide for uploading your packet to Patent Center, including fee verification and submission checklist. |

---

## How It Works

### The Dossier

Everything flows through a single JSON file: `patent_dossier/dossier.json`. It persists across sessions so Claude never re-asks a question you've already answered.

```bash
python scripts/dossier.py status      # Where am I in the workflow?
python scripts/dossier.py validate    # Am I ready to file?
python scripts/dossier.py export      # Full markdown summary
```

### The Workflow

```
  Phase 0   INTAKE          /patent:start
     |      Inventors, entity status, disclosures, employer flags
     v
  Phase 4   PRIOR ART       /patent:priorart
     |      Search, comparison matrix, threat assessment
     v
  Phase 5   DRAFTING        /patent:draft
     |      Full provisional specification (all USPTO sections)
     v
  Phase 7-8 REVIEW          /patent:review
     |      Enablement check + red-team attack (13 vectors)
     v
  [optional] CONTRARIAN     /patent:contrarian
     |       Legal viability (101/102/103/112) + commercial analysis
     v
  [optional] EXPANSION      /patent:expand
     |       5-10 adjacent patentable ideas for portfolio strategy
     v
  Phase 9   PACKET          /patent:check + /patent:forms
     |      Filing checklist, SB/16 cover sheet, PDF generation
     v
  Phase 10  UPLOAD          /patent:upload
            Patent Center submission walkthrough
```

### Generated Documents

```
patent_dossier/
  dossier.json                         # Machine-readable state
  01_intake.md                         # Inventor and disclosure records
  05_prior_art_plan.md                 # Search methodology and queries
  06_comparison_matrix.md              # Prior art analysis with threat levels
  07_provisional_draft_v1.md           # THE specification (versioned)
  09_support_matrix.md                 # Enablement verification
  10_red_team_review.md                # 13-vector adversarial review
  14_contrarian_analysis.md            # Viability scorecard + mitigations
  15_expansion_portfolio.md            # Adjacent patentable ideas
  USPTO_Specification_*.pdf            # Upload-ready specification PDF
  USPTO_Claims.pdf                     # Upload-ready claims PDF
  USPTO_Abstract.pdf                   # Upload-ready abstract PDF
  USPTO_SB16_FILLED_*.pdf              # Auto-filled cover sheet
```

---

## Install

```bash
git clone https://github.com/deesatzed/Patent-It-claude.git
cd Patent-It-claude
bash install.sh --global
pip install -r requirements.txt
```

This installs:
- The AI skill to `~/.claude/skills/patent-copilot/`
- 9 slash commands to `~/.claude/commands/patent/`
- 3 Python scripts to your project's `scripts/` directory
- Downloads the USPTO SB/16 form template

Then in any project directory:

```bash
python scripts/dossier.py init
# Open Claude Code and type: /patent:start
```

---

## The Three Features That Set This Apart

### 1. Contrarian Analysis -- The Patent Killer

Most patent tools help you file. This one tries to **destroy your patent first**.

`/patent:contrarian` attacks your invention across six dimensions:

| Attack | What It Tests |
|--------|--------------|
| **35 USC 101** | Is this patentable subject matter? Does it survive Alice/Mayo? |
| **35 USC 102** | Has anyone already done this? Single-reference anticipation check. |
| **35 USC 103** | Is this obvious? Would combining 2-3 references get you here? |
| **35 USC 112** | Can someone actually build this from your spec? |
| **Commercial Value** | Is this patent worth the paper it's printed on? |
| **Design-Around** | How easily can a competitor avoid your claims? |

Every attack comes with a specific mitigation. You get a scorecard:

```
PATENT STRENGTH SCORECARD
===============================================
  101 Subject Matter:    PASS
  102 Anticipation:      AT RISK
  103 Non-Obviousness:   PASS
  112 Enablement:        PASS
  Commercial Value:      MEDIUM
  Design-Around Risk:    MEDIUM
-----------------------------------------------
  OVERALL:  VIABLE WITH WORK
===============================================
```

### 2. Idea Expansion -- One Patent Becomes Ten

`/patent:expand` takes your core invention and systematically generates adjacent patentable ideas using:

- **TRIZ Inventive Principles** -- 40 proven methods for systematic invention (Segmentation, Dynamization, Nesting, etc.)
- **Analogical Transfer** -- Apply your solution's abstract principle to unrelated domains
- **Domain Substitution** -- Swap technical components (Bluetooth to UWB, cloud to edge, text to multimodal)
- **Constraint Inversion** -- What if you removed, reversed, or maximized each assumption?

Each idea comes scored for novelty, non-obviousness, and commercial potential. The output is a prioritized portfolio strategy.

### 3. Prior Art Search -- Know Your Landscape

`/patent:priorart` constructs targeted search queries from your invention's novel concepts, then searches across:

- Google Patents (US + worldwide)
- USPTO PatentsView
- Lens.org (global patent families + scholarly articles)
- Espacenet (European/worldwide)
- arXiv, IEEE Xplore, PubMed (non-patent literature)

Each reference gets a structured analysis: what it teaches, how your invention differs, the type of delta (structure/function/result/application), and a threat level (HIGH/MEDIUM/LOW).

---

## Built and Battle-Tested

This isn't a demo. Patent-It-Claude was developed by using it to file a real provisional patent application. Every bug discovered during that process -- PDF rendering failures, form field crashes, dossier state corruption -- was fixed and pushed to this repo.

The real filing produced:
- A 14-page USPTO-compliant specification PDF
- A 9-page formal claims document (18 claims)
- An auto-filled SB/16 cover sheet
- All formatted to USPTO requirements (8.5x11, 1" margins, 12pt Times-Roman, 1.5x spacing, page numbers)

**130 automated tests** verify the entire system.

---

## What This Tool Will NOT Do

- Provide legal advice or guarantees
- Submit anything to USPTO on your behalf
- Make legal determinations about inventorship or ownership
- Replace a registered patent attorney or agent
- Quote exact fee amounts (always directs you to verify at [fees.uspto.gov](https://fees.uspto.gov))

This tool flags when you need an attorney and tells you exactly why.

---

## Architecture

```
Patent-It-claude/
  skill/SKILL.md              # 333 lines -- AI behavior spec, 10-phase workflow
  commands/patent/             # 9 command files, 1,597 lines total
  scripts/
    dossier.py                 # 572 lines -- JSON state engine
    format_spec.py             # 693 lines -- Markdown-to-PDF (USPTO-compliant)
    fill_sb16.py               # 411 lines -- SB/16 form auto-filler
  tests/
    test_validation_strategy.py  # 1,379 lines -- 130 tests
```

**Total: ~5,000 lines.** No frameworks. No external APIs beyond Claude itself. Pure Python + Markdown.

---

## Requirements

- [Claude Code](https://claude.ai/code) (CLI)
- Python 3.8+
- `pypdf` `reportlab` `markdown` `pillow` (see `requirements.txt`)

---

## License

Apache-2.0 -- includes an explicit patent grant (Section 3). See [LICENSE](LICENSE).

---

## Contributing

Issues and PRs welcome. If you use this to file a patent, we'd love to hear about it.

---

*This tool is a drafting and procedural aid. It is not legal advice. Consult a registered U.S. patent attorney or agent for legal guidance.*
