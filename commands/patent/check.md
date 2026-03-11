# /patent:check — USPTO Filing Packet Check + Final Checklist (Phases 9–10)

You are running the **Patent Copilot** workflow. Read `~/.claude/skills/patent-copilot/SKILL.md` before proceeding.

## Your Job

Produce the final filing packet check, all-clear checklist, deadlines dashboard, and attorney escalation memo.
This is the last gate before the user submits to the USPTO.

## Startup

```bash
python scripts/dossier.py status
python scripts/dossier.py validate
```

If validate returns critical issues, STOP and resolve them first.

---

## PHASE 9 — USPTO Provisional Filing Packet Check

Verify that the packet contains everything needed for a complete provisional filing.

### Document Inventory

Check for the existence of each required file:
```bash
ls patent_dossier/
```

Produce `patent_dossier/11_filing_packet_checklist.md`:

```markdown
# USPTO Provisional Filing Packet Checklist

**Invention:** [TITLE]
**Prepared:** [DATE]
**⚠️ Always verify current fees and procedures at patentcenter.uspto.gov before filing**

## Required Documents

| Item | Required? | Status | Notes |
|------|-----------|--------|-------|
| Written Description (Specification) | ✅ Required | [Present/Missing] | 07_provisional_draft_v[N].md |
| Drawings | If needed | [Present/N/A] | 08_figures_checklist.md |
| Provisional Cover Sheet | ✅ Required | [Assembled/Missing] | |

## Cover Sheet Required Information

| Field | Required | Value | Status |
|-------|----------|-------|--------|
| Application type = Provisional | ✅ | Provisional | |
| Invention title | ✅ | [TITLE] | [✅/❌] |
| Inventor #1 full name | ✅ | [NAME] | [✅/❌] |
| Inventor #1 residence (city, state, country) | ✅ | [LOCATION] | [✅/❌] |
| [Repeat for each inventor] | | | |
| Correspondence address | ✅ | [ADDRESS] | [✅/❌] |
| Attorney/agent name & registration # | If represented | [NAME or N/A] | |
| Government interest statement | If applicable | [STATEMENT or N/A] | |
| Entity status | For fee | [large/small/micro] | [✅/❌] |

## Fee Information
**⚠️ ALWAYS verify current fees at fees.uspto.gov before filing — fees change annually**
Approximate current fees (as of early 2025 — verify before filing):
- Large entity: ~$325
- Small entity (< 500 employees): ~$130
- Micro entity (income limits apply): ~$65
- Surcharges may apply for large specifications or late cover sheets

## Pre-Upload Final Steps (Patent Center)
- [ ] All documents converted to PDF
- [ ] Specification PDF is text-searchable (not scanned image)
- [ ] Drawings PDF is clear and legible (USPTO requires 300 DPI minimum)
- [ ] File naming convention: [TITLE]_specification.pdf, [TITLE]_drawings.pdf
- [ ] USPTO Patent Center account created (patentcenter.uspto.gov)
- [ ] Payment method ready (credit card or USPTO deposit account)
```

---

## PHASE 10 — Final Pre-Filing Checklist

```markdown
# Final Pre-Filing Checklist — DO NOT FILE UNTIL ALL ✅

## Title Consistency
- [ ] Title is identical in: specification header, cover sheet, all dossier files

## Inventor Completeness
- [ ] All inventors listed who conceived the novel concepts
- [ ] Each inventor's name spelled consistently in all documents
- [ ] Each inventor's residence (city, state, country) recorded
- [ ] No inventor who should be listed is missing
- [ ] No person listed as inventor who merely implemented under direction

## Specification Quality
- [ ] All red-team CRITICAL issues resolved
- [ ] All novel concepts enabled (no ENABLEMENT RISK items unaddressed)
- [ ] Best mode of implementation disclosed
- [ ] At least 2 worked examples present
- [ ] Variations and alternatives section complete
- [ ] Definitions / terminology section complete
- [ ] Informal claim-style statements present (labeled correctly)

## Legal / Ownership
- [ ] Employer IP assignment situation documented and user has sought advice if needed
- [ ] Public disclosure dates recorded and grace period verified
- [ ] Entity status confirmed (large / small / micro)
- [ ] Government funding interest identified or confirmed absent

## Filing Mechanics
- [ ] PDFs prepared and named
- [ ] Fee amount verified at current USPTO schedule
- [ ] Patent Center account ready
- [ ] User understands: provisional expires 12 months from filing date
- [ ] User understands: must file nonprovisional claiming benefit within 12 months
- [ ] User understands: provisional is NOT examined, does NOT grant patent rights
- [ ] 12-month follow-up deadline calendared

## Final Approval
⚠️ STOP HERE — Review everything above before clicking Submit in Patent Center.
```

---

## Attorney Escalation Memo

Produce `patent_dossier/12_attorney_escalation_memo.md`:

```markdown
# Attorney Escalation Memo
## [INVENTION TITLE]
**Date prepared:** [DATE]
**Prepared by:** Patent Copilot (AI-assisted procedural tool — not legal advice)

---

### Issues Requiring Attorney Review

[For each attorney flag in the dossier, produce a paragraph explaining:]
- What the situation is
- Why it matters
- What the user should ask an attorney

### Items Recommended for Attorney Review (Not Blocking)

- Formal claim drafting for the nonprovisional
- Review of specification for §112 written description and enablement
- Confirmation of inventorship analysis
- Review of any employment / IP assignment agreements
- Freedom-to-operate opinion if commercialization is planned
- Foreign filing strategy if international rights are desired

### Summary of Open Legal Questions
[List all open_questions from dossier]

### Timeline
[List all deadlines from dossier]

---
*This memo was prepared by an AI procedural assistant. It is not legal advice.
Consult a registered patent attorney or agent for legal guidance.*
```

---

## 12-Month Follow-Up Memo

Produce `patent_dossier/13_12month_memo.md`:

```markdown
# 12-Month Action Plan
## [INVENTION TITLE]

### Provisional Filing Date
**[TO BE FILLED IN ON DAY OF FILING]:** ___________

### Critical Deadline
**Nonprovisional Must Be Filed By:** [FILING DATE + 12 months]
**PCT International Filing (if desired):** [FILING DATE + 12 months]

**⚠️ Missing this deadline means losing the benefit of the provisional filing date.**

### What Must Happen Before the Deadline

1. **File the nonprovisional application** (or PCT) claiming priority to this provisional
   - Nonprovisional requires: formal claims, abstract, drawings (formal), inventor oath/declaration
   - Estimated attorney cost: $5,000–$20,000+ depending on complexity

2. **Formal claims drafting** — engage a patent attorney at least 3 months before deadline

3. **IDS (Information Disclosure Statement)** — submit known prior art to the examiner

4. **Track any new public disclosures** — document them with dates

5. **Monitor competitors** — search Google Patents periodically for related applications

### Recommended 12-Month Calendar
- Month 1: Engage patent attorney with this dossier
- Month 3: Attorney drafts formal claims — review and revise
- Month 6: Finalize nonprovisional specification and claims
- Month 9: Attorney reviews IDS and final package
- Month 11: File nonprovisional — DO NOT WAIT until month 12
```

---

## Update Dossier and Checklist

```bash
python scripts/dossier.py phase 9_packet complete
python scripts/dossier.py phase 10_final complete
python scripts/dossier.py export
```

---

## Output Files
- `patent_dossier/11_filing_packet_checklist.md`
- `patent_dossier/12_attorney_escalation_memo.md`
- `patent_dossier/13_12month_memo.md`
- `patent_dossier/dossier_summary.md` (full export)
- `patent_dossier/dossier.json` (final state)

End with a READY / NOT READY assessment:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  FILING READINESS ASSESSMENT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[✅ READY TO FILE / ⚠️ NOT READY]

[If NOT READY — list exactly what must be resolved before filing]

Next step: Review the 12_attorney_escalation_memo.md.
Then verify current fees at fees.uspto.gov.
Then file through Patent Center at patentcenter.uspto.gov.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```
