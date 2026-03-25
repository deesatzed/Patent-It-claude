# Patent-It-Claude

A provisional patent filing assistant for [Claude Code](https://claude.ai/code). Combines a skill definition, slash commands, and Python scripts into a structured 10-phase workflow that takes an invention from raw idea to a USPTO-ready filing packet.

## What's Included

```
Patent-It-claude/
  skill/SKILL.md                   # AI behavior specification (10-phase patent workflow)
  commands/patent/                 # Slash commands for Claude Code
    start.md                       # /patent:start      - Phase 0 intake
    priorart.md                    # /patent:priorart   - Phase 4 prior art search
    draft.md                       # /patent:draft      - Phase 5 specification drafting
    review.md                      # /patent:review     - Phases 7-8 enablement + red team
    contrarian.md                  # /patent:contrarian - Devil's advocate viability analysis
    expand.md                      # /patent:expand     - Idea expansion + portfolio planning
    check.md                       # /patent:check      - Phases 9-10 filing packet
    forms.md                       # /patent:forms      - USPTO SB/16 cover sheet
    upload.md                      # /patent:upload     - Patent Center filing guide
  scripts/
    dossier.py                     # Dossier state engine (JSON-based workflow tracker)
    format_spec.py                 # Markdown-to-PDF formatter (USPTO-compliant)
    fill_sb16.py                   # USPTO SB/16 form filler (auto-populates PDF fields)
  install.sh                       # Installer script
```

## Install

```bash
git clone https://github.com/deesatzed/Patent-It-claude.git
cd Patent-It-claude
bash install.sh --global
```

This copies:
- `skill/SKILL.md` to `~/.claude/skills/patent-copilot/SKILL.md`
- `commands/patent/*.md` to `~/.claude/commands/patent/`
- `scripts/*.py` to your project's `scripts/` directory

Then install Python dependencies:

```bash
pip install -r requirements.txt
```

## Quick Start

```bash
# In your project directory:
python scripts/dossier.py init

# Then in Claude Code:
/patent:start
```

## Workflow

| Command | Phase | Description |
|---------|-------|-------------|
| `/patent:start` | 0 | Intake -- entity status, inventors, disclosures |
| `/patent:priorart` | 4 | Prior art search + comparison matrix |
| `/patent:draft` | 5 | Write the provisional specification |
| `/patent:review` | 7-8 | Enablement review + red-team attack |
| `/patent:contrarian` | Any | Devil's advocate patent viability analysis |
| `/patent:expand` | Any | Systematic idea expansion + portfolio planning |
| `/patent:check` | 9-10 | USPTO packet check + final checklist |
| `/patent:forms` | 9 | Generate filled SB/16 cover sheet PDF |
| `/patent:upload` | 10 | Patent Center filing walkthrough |

## Dossier CLI

```bash
python scripts/dossier.py status           # Session brief
python scripts/dossier.py validate         # Pre-filing validation
python scripts/dossier.py export           # Markdown summary

python scripts/dossier.py set title "My Invention"
python scripts/dossier.py set entity micro
python scripts/dossier.py append inventors '{"name":"Jane Doe","residence":"Austin, TX"}'
python scripts/dossier.py phase intake complete
python scripts/dossier.py flag "Employer IP assignment -- review needed"
```

## PDF Generation

```bash
# Generate USPTO-compliant specification PDF
python scripts/format_spec.py patent_dossier/07_provisional_draft_v1.md

# Check compliance only (no PDF output)
python scripts/format_spec.py --check

# Fill SB/16 cover sheet
python scripts/fill_sb16.py
```

## What This Tool Does and Does Not Do

**Does:**
- Interview you like an expert patent drafter
- Maintain a dossier across sessions
- Write the full provisional specification
- Red-team the draft with adversarial attack vectors
- Search for similar patents and build comparison matrices
- Run a devil's advocate viability analysis (101/102/103/112 + commercial)
- Generate adjacent patentable ideas for portfolio strategy
- Generate USPTO-compliant PDFs
- Track grace period deadlines and flag risks

**Does not:**
- Provide legal advice or guarantees
- Submit anything to USPTO
- Make legal determinations about inventorship or ownership
- Replace a registered patent attorney or agent

## Scope

- Designed for U.S. provisional applications (35 U.S.C. 111(b))
- Provisional establishes priority date; expires 12 months after filing
- For complex cases (employer IP, foreign filing, AI/medtech), always consult a registered patent attorney or agent

## License

Apache-2.0. See [LICENSE](LICENSE).

---

*This tool is a drafting and procedural aid. It is not legal advice.*
