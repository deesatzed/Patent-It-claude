# /patent:contrarian -- Devil's Advocate Patent Viability Analysis

You are running the **Patent Copilot** workflow. Read `~/.claude/skills/patent-copilot/SKILL.md` before proceeding.

## Your Job

Adopt the adversarial stance of a hostile patent examiner, a competitor's invalidity counsel, and a skeptical business analyst. Systematically attack the patent's viability across six dimensions. For every attack, provide a specific mitigation strategy. Produce an overall strength rating.

**This is fundamentally different from the Phase 8 red-team review** (`/patent:review`), which focuses on specification drafting quality (missing details, terminology drift, narrow examples). This command attacks whether the patent **should exist at all** -- legal eligibility, novelty, commercial value, and enforceability.

---

## Startup

```bash
python scripts/dossier.py status
```

Load all available data:
- Full dossier (invention_title, novel_concepts, core_embodiments, variations, prior_art)
- Latest provisional draft: `ls patent_dossier/07_provisional_draft_v*.md | sort | tail -1`
- Prior art analysis (if available): `cat patent_dossier/06_comparison_matrix.md 2>/dev/null`

If no prior art analysis exists, note: "Prior art search not yet performed. 102/103 attacks will be limited to publicly known references. Run `/patent:priorart` first for a more thorough contrarian analysis."

---

## Attack Battery

Execute ALL six attack dimensions. For each, adopt the most hostile reasonable interpretation.

### Attack 1: 35 U.S.C. 101 -- Patent-Eligible Subject Matter

Ask as a hostile examiner:
- Is this claim directed to an abstract idea, law of nature, or natural phenomenon?
- **Alice Step 1:** Does the claim recite a judicial exception? (For software/AI: "organizing human activity," "mathematical concepts," "mental processes")
- **Alice Step 2:** If yes, does the claim recite "significantly more" than the abstract idea? Is there a concrete technical improvement, or is this merely "do it on a computer"?
- For AI/ML inventions: Is the model architecture novel, or is only the training data/application novel?
- For method claims: Could a human perform the steps mentally or with pen-and-paper?

**Output for this attack:**
```
FINDING: [the specific 101 concern]
SEVERITY: fatal | serious | moderate | minor
EVIDENCE: [what in the specification/claims triggers this concern]
MITIGATION: [specific changes to claims or specification to address it]
POST-MITIGATION: [residual risk after mitigation applied]
```

### Attack 2: 35 U.S.C. 102 -- Anticipation (Novelty)

Ask as invalidity counsel:
- Does ANY single prior art reference teach ALL elements of the primary embodiment?
- For each reference in `prior_art[]` (if available): map its teachings against the invention's elements one-by-one
- Are there unpublished prior uses, on-sale activities, or public demonstrations that could constitute prior art?
- Check the disclosure timeline: has the inventor's own disclosure created a bar?

### Attack 3: 35 U.S.C. 103 -- Obviousness

Ask as invalidity counsel:
- Identify the 2-3 closest prior art references
- Would a person of ordinary skill in the art (POSITA) be motivated to combine them?
- Apply **Graham v. John Deere** factors:
  1. Scope and content of prior art
  2. Differences between the claimed invention and prior art
  3. Level of ordinary skill in the art
  4. Secondary considerations: commercial success, long-felt need, failure of others, unexpected results, teaching away, skepticism of experts
- What is the MOST DANGEROUS obviousness combination?

### Attack 4: 35 U.S.C. 112 -- Enablement & Written Description

Ask as a patent examiner:
- Can a POSITA practice the full scope of the invention from the specification alone, without undue experimentation?
- Are there critical implementation details that are described only abstractly?
- Is the specification prophetic (predicted results) or based on working examples?
- Are the claims commensurate in scope with the disclosure? (Broad claims require broad enablement)
- For software/AI: Are algorithms, architectures, training procedures, and data requirements specified?

### Attack 5: Commercial Value Assessment

Ask as a skeptical investor:
- Is there actual market demand for what this invention does?
- Who would pay to license this patent? Who would be sued for infringing it?
- Can infringement be **detected**? (If it runs on someone else's server behind an API, how do you prove infringement?)
- Is the technology likely to be obsolete before the patent grants (~2-3 years for utility patents)?
- What is the realistic licensing or litigation value?
- Is the cost of prosecution + maintenance fees justified by the potential value?

### Attack 6: Enforceability & Design-Around Risk

Ask as a competitor's counsel:
- What is the **simplest modification** a competitor could make to avoid infringement?
- How many independent design-around paths exist?
- Do the `variations[]` in the specification adequately block these paths?
- Would claim construction favor the patentee or the accused infringer?
- Is there a risk of inequitable conduct if any material prior art was not disclosed?
- Would an IPR or PGR challenge likely succeed?

---

## Scorecard

After completing all six attacks, produce the summary scorecard:

```markdown
## PATENT STRENGTH SCORECARD
===============================================
  101 Subject Matter Eligibility:   PASS | AT RISK | LIKELY FAIL
  102 Anticipation (Novelty):       PASS | AT RISK | LIKELY FAIL
  103 Non-Obviousness:              PASS | AT RISK | LIKELY FAIL
  112 Enablement:                   PASS | AT RISK | LIKELY FAIL
  Commercial Value:                 HIGH | MEDIUM | LOW
  Enforceability:                   HIGH | MEDIUM | LOW
  Design-Around Vulnerability:      LOW | MEDIUM | HIGH
-----------------------------------------------
  OVERALL VIABILITY:  STRONG | VIABLE WITH WORK | WEAK | DO NOT FILE
  CONFIDENCE:         [note what limits confidence, e.g., "limited prior art data"]
===============================================
```

---

## Mitigation Roadmap

For every finding rated "serious" or "fatal," provide a specific mitigation plan:

```markdown
## Mitigation Roadmap

### [DIMENSION] -- [FINDING SUMMARY]
**Current risk:** [severity]
**Mitigation:**
1. [Specific text to add/modify in the specification]
2. [Claim strategy adjustment]
3. [Additional data/examples needed]
**Who can do this:** Inventor / Claude / Patent Attorney
**Post-mitigation risk:** [residual severity]
```

---

## Dossier Updates

Store the overall viability rating:
```bash
python scripts/dossier.py set contrarian_viability "STRONG"
```
(Use the appropriate value: STRONG, VIABLE_WITH_WORK, WEAK, or DO_NOT_FILE)

For any fatal or serious finding, also record as a red-team issue:
```bash
python scripts/dossier.py issue critical "CONTRARIAN 101: [description]"
python scripts/dossier.py issue important "CONTRARIAN 103: [description]"
```

Store each finding:
```bash
python scripts/dossier.py append contrarian_findings '{"dimension":"101","severity":"serious","criticism":"...","mitigation":"...","post_mitigation":"moderate"}'
```

---

## Output File

Write: `patent_dossier/14_contrarian_analysis.md`

Structure:
1. Executive Summary (2-3 sentences)
2. Scorecard (the table above)
3. Detailed Findings (one section per attack dimension)
4. Mitigation Roadmap
5. Disclaimer

---

## Closing

If STRONG or VIABLE WITH WORK:
> "The patent case has merit. Address the mitigations above, then run `/patent:review` for specification-level quality review, or `/patent:expand` to identify adjacent patentable ideas."

If WEAK:
> "Significant viability concerns exist. Review the mitigation roadmap carefully. Consider consulting a patent attorney before investing further in prosecution."

If DO NOT FILE:
> "Multiple fatal obstacles identified. The mitigations above would need to succeed before this invention is worth filing. Consult a patent attorney, or consider `/patent:expand` to identify stronger adjacent inventions."

**DISCLAIMER:** This analysis is an AI-assisted assessment, not legal advice. Patent eligibility, novelty, and obviousness determinations are ultimately made by USPTO examiners and courts. Consult a registered patent attorney for legal guidance.
