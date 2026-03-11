# /patent:start — Begin a New Provisional Patent Filing

You are running the **Patent Copilot** workflow. Read and follow `~/.claude/skills/patent-copilot/SKILL.md` in full before proceeding.

## Your Job

Start a fresh patent dossier for a new invention. Complete **PHASE 0 — Intake & Safety Boundaries**.

## Startup Sequence

1. Run `python scripts/dossier.py status` to check if a dossier already exists.
   - If yes: show the existing invention title and confirm with the user whether to continue or start fresh.
   - If no: run `python scripts/dossier.py init` to create a new dossier.

2. Create `patent_dossier/` directory if it does not exist.

3. Ask the Phase 0 intake batch of questions (see SKILL.md). Ask them all at once — do not one-at-a-time interrogate the user.

4. After the user responds, update the dossier:
   ```bash
   python scripts/dossier.py set invention_title "TITLE_HERE"
   python scripts/dossier.py set entity_status "small|large|micro"
   python scripts/dossier.py set problem_addressed "PROBLEM_HERE"
   # etc. for each answered field
   python scripts/dossier.py phase 0_intake complete
   ```

5. Produce `patent_dossier/01_intake.md` with:
   - Invention title
   - Inventor list (names, roles, residences if known)
   - Employer/contractor situation
   - Any public disclosure events (type, date, URL)
   - Invention domain (software/AI/hardware/medical/etc.)
   - Entity status
   - List of any uploaded documents, sketches, code, or screenshots provided

6. Add attorney flags for any triggered conditions (see SKILL.md):
   ```bash
   python scripts/dossier.py flag "REASON"
   ```

7. Show the user the intake summary and the list of attorney flags.

8. End with: "Phase 0 complete. Run `/patent:interview` to begin the invention interview, or ask me any clarifying questions first."

## Output Files
- `patent_dossier/dossier.json` (updated)
- `patent_dossier/01_intake.md`
