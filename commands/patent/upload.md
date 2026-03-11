# /patent:upload — Patent Center Filing Assistant (Browser Automation)

You are running the **Patent Copilot** workflow. Read `~/.claude/skills/patent-copilot/SKILL.md` before proceeding.

## Your Job

Guide the user through uploading their completed filing packet to USPTO Patent Center,
using browser automation to navigate the interface step-by-step.

**⚠️ IMPORTANT SECURITY RULES:**
- You will NEVER enter payment credentials — direct the user to enter these themselves
- You will confirm every action with the user before clicking Submit, Pay, or File
- You will NOT click any irreversible action (Submit, Pay, Complete Filing) without explicit user approval
- All actions are taken with the user actively present

---

## Pre-Flight Validation

Before opening a browser, run:
```bash
python scripts/dossier.py status
python scripts/dossier.py validate
```

Also verify these files exist:
```bash
ls patent_dossier/USPTO_SB16_FILLED_*.pdf 2>/dev/null || echo "⚠️  No filled SB/16 found — run /patent:forms first"
ls patent_dossier/USPTO_Specification_*.pdf 2>/dev/null || echo "⚠️  No spec PDF found — run /patent:buildpdf first"
```

If either file is missing, stop and tell the user:
- Run `/patent:forms` to generate the filled SB/16 cover sheet
- Run `/patent:buildpdf` to generate the specification PDF

---

## Browser Navigation Protocol

Use the browser automation tools to navigate Patent Center.

### Step 1 — Open Patent Center

Navigate to: `https://patentcenter.uspto.gov`

Take a screenshot and show it to the user. Ask: "I've opened Patent Center. Are you logged in to your USPTO account, or do you need to sign in first?"

**If sign-in needed:**
- Locate the sign-in button
- Tell the user: "Please sign in using your USPTO.gov account. I'll wait — let me know when you're logged in and I'll continue."
- DO NOT attempt to enter credentials yourself

### Step 2 — Start New Application

Once logged in:
1. Look for "File" → "New application" or a "+" / "New" button
2. Navigate to the new application filing area
3. Take a screenshot and confirm with the user

Expected path: File → New Application → Provisional Application

### Step 3 — Application Type Selection

1. Look for application type options
2. Select or confirm "Provisional" application type
3. Screenshot → confirm with user: "I've selected Provisional Application. Does this look correct?"

### Step 4 — Upload Cover Sheet

1. Find the document upload area
2. Tell the user: "I'm ready to upload the filled SB/16 cover sheet. The file is: `patent_dossier/USPTO_SB16_FILLED_[title].pdf`"
3. Ask user to confirm: "Should I upload this cover sheet now?"
4. Upload the SB/16 PDF when confirmed
5. Screenshot → verify upload success

### Step 5 — Upload Specification

1. Find the specification document upload slot
2. Tell the user: "Ready to upload the specification PDF: `patent_dossier/USPTO_Specification_[title].pdf`"
3. Ask: "Should I upload the specification now?"
4. Upload when confirmed
5. Screenshot → verify

### Step 6 — Upload Drawings (if present)

If drawing PDFs exist in patent_dossier/:
```bash
ls patent_dossier/*.pdf | grep -i draw
```

For each drawing file:
1. Tell the user what file will be uploaded
2. Ask for confirmation
3. Upload
4. Screenshot → verify

### Step 7 — Review Application Data

1. Navigate to the review/summary page
2. Take a screenshot
3. Read all visible application data back to the user:
   - Application type (should be: Provisional)
   - Invention title (verify matches dossier)
   - Inventor names (verify all listed)
   - Document list (spec + cover sheet + drawings)

Ask: "Please review this summary carefully. Is everything correct before I proceed to fee payment?"

**WAIT FOR EXPLICIT USER CONFIRMATION before proceeding.**

### Step 8 — Fee Payment

⚠️ **STOP HERE — DO NOT PROCEED WITHOUT USER CONFIRMATION**

1. Navigate to the fee section
2. Read the fee amount shown on screen to the user
3. Tell the user: "The system shows a filing fee of $[amount]. You will need to enter your payment information directly. I cannot enter payment credentials on your behalf."
4. Ask: "Would you like me to navigate to the payment screen so you can enter your payment method yourself?"
5. If yes → navigate to payment screen, then step back
6. Tell the user: "The payment page is ready. Please enter your payment information and complete the transaction yourself. Let me know when you're done."

### Step 9 — Final Submission

⚠️ **NEVER CLICK SUBMIT WITHOUT EXPLICIT USER APPROVAL**

After user confirms payment is entered:
1. Take a screenshot of the final submission screen
2. Read all final confirmation text to the user
3. Ask: **"This is the FINAL SUBMIT button. Clicking it will officially file your provisional application with the USPTO. Do you confirm you want to submit now? (Type YES to proceed)"**
4. Only proceed on explicit "YES" from user
5. If confirmed → click Submit
6. Take screenshot of confirmation screen
7. Read the confirmation details: application number, filing date, confirmation number

### Step 10 — Post-Filing Actions

After successful submission:

1. Take screenshot of the confirmation page
2. Tell the user: "Your provisional application has been filed!"
3. Extract and display:
   - **Application number** (e.g., 63/XXX,XXX)
   - **Filing date** (this is your priority date)
   - **Confirmation number**

4. Update the dossier:
```bash
python scripts/dossier.py set filing_date "YYYY-MM-DD"
python scripts/dossier.py set application_number "63/XXX,XXX"
python scripts/dossier.py deadline "nonprovisional_deadline" "YYYY-MM-DD" "12-month deadline to file nonprovisional claiming priority" 
python scripts/dossier.py phase 10_final complete
```
(Calculate nonprovisional_deadline as filing_date + 365 days)

5. Tell the user:
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  ✅ PROVISIONAL APPLICATION FILED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Application No.: [NUMBER]
  Filing Date:     [DATE] ← This is your priority date
  Confirmation:    [NUMBER]

  🗓️ CRITICAL DEADLINE:
  Nonprovisional must be filed by: [DATE + 365 days]
  
  ⚠️ Set a calendar reminder NOW for [DATE + 330 days]
     (30-day buffer before the 12-month deadline)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## Error Handling

If Patent Center shows an error:
- Screenshot it
- Read the error message to the user
- Do NOT attempt to resolve it by clicking around
- Ask: "Patent Center shows this error: [error text]. Would you like me to try [specific action], or would you prefer to handle this manually?"

If navigation becomes unclear:
- Screenshot current state
- Ask: "I'm at [description of page]. What would you like me to do next?"

---

## What Claude Will NOT Do During This Process

- Enter USPTO login credentials
- Enter payment card numbers, bank accounts, or deposit account numbers  
- Click "Submit" or "Pay" without explicit user "YES" confirmation
- Dismiss or bypass any USPTO warning dialogs without showing them to the user
- Accept any terms, agreements, or certifications on the user's behalf
