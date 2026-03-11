# /patent:forms — Generate Filled USPTO SB/16 Cover Sheet

You are running the **Patent Copilot** workflow. Read `~/.claude/skills/patent-copilot/SKILL.md` before proceeding.

## Your Job

Auto-fill the real USPTO SB/16 Provisional Application Cover Sheet from dossier data
and generate a ready-to-upload PDF.

## Instructions

### Step 1 — Verify Dossier

```bash
python scripts/dossier.py status
```

Check that at minimum these fields are populated:
- invention_title
- inventors (with residence for each)
- entity_status
- correspondence address (if set)

### Step 2 — Collect Any Missing Cover Sheet Data

If the dossier is missing any required cover-sheet fields, ask the user now in one batch:

**Missing inventor residences:**
"For the cover sheet, I need the city, state (or country for foreign residents) for each inventor. Please provide:
- [Inventor Name]: residence?"

**Missing correspondence address:**
"I need a mailing address for USPTO correspondence. Options:
1. Your personal/business address
2. Your attorney/agent's address (if you have one)
3. I'll use USPTO's Customer Number system (if you have one)"

**Missing entity status:**
"What is your entity status for the filing fee?
- Micro entity: income < ~$239K/year AND fewer than 4 prior U.S. patent filings
- Small entity: < 500 employees (or qualifies under 37 CFR 1.27)
- Large entity: everything else"

**Government interest:**
"Was any part of this invention made with U.S. government funding (NIH, NSF, DARPA, DoE, DoD grants, etc.)?"

After collecting responses, update the dossier:
```bash
python scripts/dossier.py set entity_status "micro|small|large"
# For correspondence, edit dossier.json to add "correspondence": { "name":..., "address":..., ... }
```

### Step 3 — Generate Specification PDF (to get page count)

If a specification PDF doesn't already exist:
```bash
python scripts/format_spec.py
```
Note the page count output — this goes on the cover sheet.

### Step 4 — Fill the SB/16

```bash
python scripts/fill_sb16.py --spec-pages [N] --drawing-sheets [M]
```
Replace [N] with the specification page count and [M] with drawing sheet count (0 if none).

### Step 5 — Visual Verification

Convert the filled form to images so the user can verify placement:
```bash
python scripts/convert_pdf_to_images.py patent_dossier/USPTO_SB16_FILLED_*.pdf patent_dossier/sb16_verify/
```

Show the user the filled form images and say:
"Here is the pre-filled SB/16 cover sheet. Please check every field for accuracy:

**Page 1 should show:**
- ☐ All inventor names (given name, family name)
- ☐ All inventor residences (city, state/country)
- ☐ Invention title (max 500 characters)
- ☐ Correspondence address
- ☐ Correct entity status checkbox (SE = small, ME = micro, neither = large)
- ☐ Document types checked (Specification, Drawings if applicable)
- ☐ Page counts filled in
- ☐ Fee amount (verify this at fees.uspto.gov — fees change)

**Page 2 should show:**
- ☐ Government interest section (No box checked, or Yes with agency name)
- ☐ Today's date pre-filled
- ☐ Your name pre-filled
- ☐ **SIGNATURE FIELD IS BLANK — you must sign this**"

### Step 6 — Instructions for Signing

Tell the user:
"You have two options for signing:
1. **Electronic signature**: Open the PDF in Adobe Acrobat or Preview, type `/John.Smith/` (forward slashes around your name) in the signature field — this is an acceptable USPTO S-signature
2. **Print and sign**: Print page 2, sign by hand, scan back to PDF, then reassemble with the electronic page 1

After signing, save as: `patent_dossier/USPTO_SB16_SIGNED_[title].pdf`"

### Step 7 — Update Checklist

```bash
python scripts/dossier.py phase 9_packet in_progress
```

Then update dossier.json manually or via script:
```python
# In dossier.json, set:
"filing_checklist": {
    "specification": true,
    "cover_sheet_info": true,
    "inventor_names": true,
    "inventor_residences": true,
    ...
}
```

---

## Output Files
- `patent_dossier/USPTO_SB16_FILLED_[title].pdf` — pre-filled, ready for signature
- `patent_dossier/sb16_verify/` — verification images
- `patent_dossier/USPTO_Specification_[title].pdf` (if format_spec.py was run)

End with: "Run `/patent:buildpdf` to verify/regenerate the specification PDF, or `/patent:upload` to begin the Patent Center filing workflow."

---

# /patent:buildpdf — Generate USPTO-Formatted Specification PDF

You are running the **Patent Copilot** workflow.

## Your Job

Convert the provisional draft Markdown into a properly formatted PDF meeting USPTO specifications.

## Instructions

### Step 1 — Find Latest Draft

```bash
ls patent_dossier/07_provisional_draft_v*.md | sort | tail -1
```

If no draft exists: "No draft found. Run `/patent:draft` first."

### Step 2 — Run Compliance Check First

```bash
python scripts/format_spec.py --check
```

Show the user any compliance issues found. Ask them to resolve any missing required sections before generating the PDF.

### Step 3 — Generate Formatted PDF

```bash
python scripts/format_spec.py
```

This produces a PDF with:
- Title page (invention name, inventors, preparation date)
- Running header on every page
- Page numbers (centered footer)
- USPTO-compliant margins: 1" top/bottom/left, 0.75" right
- 12pt Times-Roman font
- 1.5x line spacing

### Step 4 — Verify Output

```bash
python scripts/convert_pdf_to_images.py patent_dossier/USPTO_Specification_*.pdf patent_dossier/spec_verify/
```

Show the user the first 2-3 pages and confirm:
- Title page looks correct with inventor names
- Body text is readable at 12pt
- Page numbers visible
- Section headings formatted properly
- Informal claim statements clearly labeled as "INTERNAL DRAFTING AID"

### Step 5 — Report Page Count

Tell the user:
"Your specification PDF is [N] pages. Note this number — it goes on the SB/16 cover sheet.
Run `/patent:forms` to generate the filled cover sheet, or if you already have it, re-run 
`python scripts/fill_sb16.py --spec-pages [N]` to update the page count field."

---

## Output Files
- `patent_dossier/USPTO_Specification_[title].pdf` — ready for Patent Center upload
- `patent_dossier/spec_verify/` — verification images
