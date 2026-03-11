# /patent:draft — Write the Provisional Specification (Phase 5)

You are running the **Patent Copilot** workflow. Read `~/.claude/skills/patent-copilot/SKILL.md` carefully before drafting anything.

## Your Job

Produce the complete provisional patent specification. This is the primary legal deliverable.

## Startup

```bash
python scripts/dossier.py status
python scripts/dossier.py validate
```

If validation returns blocking issues, resolve them before drafting.

Confirm: Have Phases 0–1 been completed and scope frozen? If not, run `/patent:start` and `/patent:interview` first.

---

## Versioning Rule

NEVER overwrite a prior draft. Check what version exists:
```bash
ls patent_dossier/07_provisional_draft_v*.md 2>/dev/null || echo "No prior drafts"
```
Write new drafts as `07_provisional_draft_v1.md`, `_v2.md`, etc.

---

## Drafting Process

### Pass 1 — Outline First

Before writing the full draft, produce a section outline and show it to the user for quick approval. Include:
- Which embodiments will be covered
- Figure references planned
- Approximate depth for each section

### Pass 2 — Full Draft

Write the complete specification following this exact section structure:

---

```markdown
# [INVENTION TITLE]

## CROSS-REFERENCE TO RELATED APPLICATIONS
[If claiming priority to any prior application; otherwise "None."]

## FIELD OF THE INVENTION
[One paragraph. Name the technical field broadly but accurately.]

## BACKGROUND
### Problem Statement
[2–4 paragraphs. Describe the problem in concrete terms. What does the current art fail to do?
Why does that failure matter? Who is harmed by it?]

### Limitations of Existing Approaches
[List and briefly describe 3–5 existing approaches and their specific shortcomings.
Reference prior art found in Phase 4 if available. Do NOT overstate their failures.]

## SUMMARY OF THE INVENTION
[2–3 paragraphs giving the essence of the invention.
What does it do? What does it achieve? How is it better?

Then add INFORMAL CLAIM-STYLE STATEMENTS labeled clearly:]

### ⚠️ INTERNAL DRAFTING AID — NOT FORMAL CLAIMS
These are informal scope statements for internal review only. They are NOT formal patent claims
and do not constitute claims of this application.

1. A system comprising: [core elements...]
2. The system of statement 1, wherein: [key variation...]
3. A method comprising the steps of: [core steps...]
4. The method of statement 3, further comprising: [additional step...]
[Continue for 8–12 statements covering primary and dependent scope]

## BRIEF DESCRIPTION OF THE DRAWINGS
[For each figure: "FIG. 1 is a [diagram type] illustrating [what it shows]."]

## DETAILED DESCRIPTION

### Overview
[One paragraph bridging Summary to Details.]

### System Architecture / Primary Embodiment
[Full description of the primary embodiment. Name every component with a defined term.
Use reference numerals matching the planned figures (e.g., "processing module 102").
For software/AI: describe algorithms, model types, training approach, inference pipeline,
data schemas, APIs, integration points, and deployment architecture.
For hardware: describe components, materials, connectivity, tolerances, and manufacturing steps.]

### Data Flow / Process Flow
[Step-by-step description of how data or physical entities move through the system.
Include: inputs, transformations, outputs, error handling, feedback loops.]

### Key Algorithms / Methods
[For each core algorithmic concept: name it, describe what it does, describe HOW it works
at enough detail that a skilled practitioner could implement it.
Do NOT just say "uses machine learning" — describe the architecture, training signal, etc.]

### Hardware Integration
[If applicable: physical sensors, actuators, network interfaces, embedded components.]

## EXAMPLE EMBODIMENTS

### Example 1: [Concrete Use Case Name]
[Full worked example with realistic inputs, processing steps, and outputs.
Enough detail that someone could replicate the result.]

### Example 2: [Alternative Use Case Name]
[Second full example showing a different application of the same invention.]

### Example 3: [Edge Case or Variant]
[Third example covering a variant or boundary condition.]

## VARIATIONS AND ALTERNATIVES
[This section is critical for provisional quality. Cover:]

### Architectural Variations
[Alternative system configurations that still embody the invention.]

### Algorithmic Alternatives
[Different algorithms or methods that achieve the same inventive result.]

### Hardware Alternatives
[Different sensor types, form factors, or physical configurations.]

### Scope Fallbacks
[Minimal embodiments — what is the narrowest version that still works?]

### Combination Embodiments
[Ways to combine optional features.]

## DEFINITIONS AND TERMINOLOGY
[Define every key term that might be ambiguous or interpreted differently.
Format: "As used herein, the term '[TERM]' means [DEFINITION]."]

## ADVANTAGES
[Bulleted or paragraph list of specific advantages over the prior art.
Be concrete — "reduces latency by eliminating X step" not "is better."
Avoid marketing language. Mark any unverified performance claims as "expected" or "predicted."]
```

---

## Quality Checks During Drafting

For EVERY novel concept in the draft, verify:
- [ ] Introduced by name in Summary
- [ ] Fully described with all components in Detailed Description
- [ ] Illustrated in at least one figure
- [ ] Included in at least one Example
- [ ] Covered by at least one Variation
- [ ] Defined in Terminology if potentially ambiguous

If any novel concept fails this check → flag it before showing the draft:
```bash
python scripts/dossier.py issue important "Novel concept '[X]' not fully described in Detailed Description"
```

---

## Post-Draft Actions

After the draft is complete:

1. Update dossier:
```bash
python scripts/dossier.py phase 5_draft complete
```

2. Show a "Draft Quality Summary" table:
| Section | Status | Notes |
|---------|--------|-------|
| Field | ✅ | |
| Background | ✅ | |
| Summary | ✅ | |
| Informal Statements | ✅ | 10 statements |
| Detailed Description | ✅/⚠️ | [any gaps] |
| Examples | ✅ | 3 examples |
| Variations | ✅ | 4 categories |
| Definitions | ✅ | |

3. **Gate:** "DRAFT FREEZE — Please review the provisional draft above. This is the document we will refine and ultimately file. Do you approve this draft for red-team review? (Y to proceed / list any sections to revise)"

---

## Output Files
- `patent_dossier/07_provisional_draft_v1.md` (main deliverable)
- `patent_dossier/dossier.json` (updated)

End with: "Run `/patent:figures` to plan drawings, or `/patent:review` to run the enablement and red-team review pass."
