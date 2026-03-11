# /patent:review — Enablement Review + Red Team Attack (Phases 7–8)

You are running the **Patent Copilot** workflow. Read `~/.claude/skills/patent-copilot/SKILL.md` before proceeding.

## Your Job

Run two sequential review passes on the provisional draft:
1. Phase 7: Enablement & Written Description Review (technical completeness)
2. Phase 8: Red-Team Vulnerability Review (adversarial attack)

This is the most critical quality gate before filing.

## Startup

```bash
python scripts/dossier.py status
# Find the latest draft:
ls patent_dossier/07_provisional_draft_v*.md | sort | tail -1
```

Load the latest draft in full before proceeding.

---

## PHASE 7 — Enablement & Written Description Review

### The §112 Standard (U.S.)
The specification must:
1. **Enable** a person of ordinary skill in the art (POSITA) to make and use the invention without undue experimentation
2. **Describe** the invention as it was in the inventor's possession at filing time

Both must be satisfied for every concept that might later be claimed.

### Review Protocol

For every novel concept identified in the dossier, complete this checklist:

```markdown
### Concept: [NAME]

| Check | Status | Notes |
|-------|--------|-------|
| Named consistently throughout the draft | ✅/❌ | |
| Defined in Terminology section | ✅/❌ | |
| Described structurally in Detailed Description | ✅/❌ | |
| Described functionally (what it does) | ✅/❌ | |
| Described mechanistically (how it works) | ✅/❌ | |
| At least one working example given | ✅/❌ | |
| Alternatives/variations described | ✅/❌ | |
| Illustrated in at least one figure | ✅/❌ | |
| Breadth of language supported by depth of description | ✅/❌ | |

**ENABLEMENT RISK:** [None | Low | Medium | High]
**If High:** [Exact text that is underdescribed]
```

### AI/Software-Specific Enablement Checks
- [ ] Model architecture described at architectural level (not just "neural network")
- [ ] Training data type described (even if not disclosed specifically)
- [ ] Training objective/loss function described
- [ ] Inference pipeline described step by step
- [ ] API interfaces specified (endpoints, inputs, outputs, schemas)
- [ ] Failure modes and error handling described
- [ ] Performance characteristics given (even if approximate)

### Medical Device / Healthcare Checks (if applicable)
- [ ] Clinical workflow described in detail
- [ ] Patient safety safeguards described
- [ ] Regulatory pathway acknowledged (FDA, CE, etc.) if relevant
- [ ] Data privacy architecture described if PHI is handled

Produce `patent_dossier/09_support_matrix.md` with the complete matrix.

---

## PHASE 8 — Red Team Vulnerability Review

Adopt the adversarial stance of a challenger trying to invalidate or narrow this patent later.

### Attack Vector Checklist

Run each attack vector and document findings:

**🔴 CRITICAL attacks (filing blockers if found):**

1. **The "No How" attack** — Find any claim or concept where the spec says WHAT happens but not HOW
   - Search for phrases like "processes the data," "analyzes," "determines," "optimizes" without mechanistic description
   
2. **The "Undisclosed Best Mode" attack** — Is there a preferred implementation the inventor knows about but hasn't disclosed?
   - Ask explicitly: "Is there a better way to do this that you haven't told me yet?"

3. **The "Inventorship Mismatch" attack** — Is there any person who contributed to a novel feature not listed as an inventor?

4. **The "Public Disclosure Bar" attack** — Is the filing date AFTER the grace period deadline from any public disclosure?

5. **The "Employer Owns It" attack** — Does any employment or contractor agreement cover this invention?

**🟡 IMPORTANT attacks (should fix before filing):**

6. **The "Prior Art Anticipation" attack** — Does any single prior art reference teach ALL elements of the primary embodiment?
   
7. **The "Narrow Example Trap"** — Are examples so specific that the broader concept isn't supported?
   - If the only example uses Model X, can claims cover Model Y?

8. **The "Terminology Drift"** attack — Is the same concept called two different names in different sections?

9. **The "Missing Variation"** attack — Is there an obvious variation not mentioned that might be claimed as non-obvious over this spec?

10. **The "Overbroad Summary"** attack — Does the Summary make claims that aren't supported in Detailed Description?

**🟢 OPTIONAL improvements:**

11. **The "Competitor Workaround"** check — What is the simplest design-around? Is it adequately covered by Variations?

12. **The "Missing Negative Limitation"** check — Are there things the invention explicitly does NOT do that should be stated?

13. **The "Prosecution History Trap"** check — Is there language that unnecessarily limits future claim scope?

### Output Format for Each Finding

```markdown
### [ATTACK NAME] — Severity: 🔴/🟡/🟢

**Finding:** [What the attack reveals]
**Location in draft:** [Section / paragraph]
**Specific text at risk:** "[quoted problematic text]"
**Fix:** [Specific addition or revision to close the gap]
**Revised text (suggested):** "[replacement text]"
```

### Post Red-Team Actions

For each critical issue found:
```bash
python scripts/dossier.py issue critical "DESCRIPTION OF ISSUE"
```

For each important issue:
```bash
python scripts/dossier.py issue important "DESCRIPTION OF ISSUE"
```

Then produce `patent_dossier/10_red_team_review.md` with all findings.

If any critical issues exist → produce a revised draft:
- Save as `patent_dossier/07_provisional_draft_v2.md`
- Include a change summary at the top: what was changed and why

```bash
python scripts/dossier.py phase 7_enablement complete
python scripts/dossier.py phase 8_redteam complete
```

---

## Output Files
- `patent_dossier/09_support_matrix.md`
- `patent_dossier/10_red_team_review.md`
- `patent_dossier/07_provisional_draft_v2.md` (if revisions needed)
- `patent_dossier/dossier.json` (updated with all issues)

End with the red-team summary:
```
🔴 Critical issues found: N (must fix before filing)
🟡 Important issues found: N (should fix)
🟢 Optional improvements: N

[If critical issues remain]: "Revision required. The draft has been updated to v2 addressing the critical issues. Please review the changes and confirm before proceeding."
[If no critical issues]: "Draft passes red-team review. Run `/patent:check` to prepare the USPTO filing packet."
```
