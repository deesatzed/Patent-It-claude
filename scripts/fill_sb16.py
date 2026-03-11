#!/usr/bin/env python3
"""
Patent Copilot — USPTO SB/16 Provisional Cover Sheet Auto-Filler
Reads patent_dossier/dossier.json and fills the actual USPTO SB/16 form.

Usage:
    python scripts/fill_sb16.py                          # fill from dossier, output to patent_dossier/
    python scripts/fill_sb16.py --dry-run                # show what would be filled, don't write
    python scripts/fill_sb16.py --sb16 /path/to/sb0016.pdf  # specify input form location
    python scripts/fill_sb16.py --out /path/to/output.pdf   # specify output path

Requirements:
    pip install pypdf reportlab pillow --break-system-packages
"""

import json
import sys
import os
import argparse
from pathlib import Path
from datetime import date

DOSSIER_FILE = Path("patent_dossier/dossier.json")

# Default SB/16 location — installer copies it to scripts/
SB16_LOCATIONS = [
    Path("scripts/sb0016.pdf"),
    Path(__file__).parent / "sb0016.pdf",
    Path("sb0016.pdf"),
]

# ── Field ID mapping: dossier → SB/16 fillable fields ─────────────────────────
# These field IDs come from extract_form_field_info.py run on the official USPTO SB/16
FIELD_MAP_TEMPLATE = {
    # Inventor rows — dynamically populated
    # Row 1
    "Given Name first and middle if anyRow1": None,   # inventor[0] given name
    "Family Name or SurnameRow1":             None,   # inventor[0] family name
    "Residence City and either State or Foreign CountryRow1": None,  # inventor[0] residence
    # Row 2
    "Given Name first and middle if anyRow2": None,
    "Family Name or SurnameRow2":             None,
    "Residence City and either State or Foreign CountryRow2": None,
    # Row 3
    "Given Name first and middle if anyRow3": None,
    "Family Name or SurnameRow3":             None,
    "Residence City and either State or Foreign CountryRow3": None,
    # Row 4
    "Given Name first and middle if anyRow4": None,
    "Family Name or SurnameRow4":             None,
    "Residence City and either State or Foreign CountryRow4": None,
    # Row 5
    "Given Name first and middle if anyRow5": None,
    "Family Name or SurnameRow5":             None,
    "Residence City and either State or Foreign CountryRow5": None,
    # Title
    "TITLE OF THE INVENTION 500 characters maxRow1": None,
    # Correspondence
    "Firm or Individual Name": None,
    "Address":    None,
    "City":       None,
    "State":      None,
    "zip code":   None,
    "Country":    None,
    "Telephone_2": None,
    "Email_2":    None,
    # Documents included
    "Number of Pages": None,    # specification page count
    "Number of Sheets": None,   # drawing sheets
    # Entity / fee
    "TOTAL FEE AMOUNT": None,
    # Gov interest
    "Yes the invention was made by an agency of the US Government The US Government agency name is": None,
    # Signature block — left for user
    "signature": "(See instructions — must be signed by inventor or attorney)",
    "DATE":       date.today().strftime("%m/%d/%Y"),
    "TYPED OR PRINTED NAME": None,
}

# Entity status → approximate fee (verify at fees.uspto.gov before filing)
ENTITY_FEES = {
    "large": "325.00",
    "small": "130.00",
    "micro": "65.00",
}

ENTITY_CHECKBOXES = {
    "small":  "SE",
    "micro":  "ME",
}


def load_dossier() -> dict:
    if not DOSSIER_FILE.exists():
        print("❌  No dossier found. Run: python scripts/dossier.py init")
        sys.exit(1)
    with open(DOSSIER_FILE) as f:
        return json.load(f)


def parse_name(full_name: str) -> tuple[str, str]:
    """Split 'First Middle Last' → (given, family). Best-effort."""
    parts = full_name.strip().split()
    if len(parts) == 1:
        return parts[0], ""
    return " ".join(parts[:-1]), parts[-1]


def find_sb16() -> Path:
    for loc in SB16_LOCATIONS:
        if loc.exists():
            return loc
    print("❌  USPTO SB/16 form not found.")
    print("    Expected at one of:")
    for loc in SB16_LOCATIONS:
        print(f"      {loc}")
    print("    Download from: https://www.uspto.gov/sites/default/files/documents/sb0016.pdf")
    print("    Then place it at scripts/sb0016.pdf")
    sys.exit(1)


def build_field_values(dossier: dict, spec_pages: int = 0, drawing_sheets: int = 0) -> list[dict]:
    """Build the field_values list for fill_fillable_fields.py format."""
    values = []

    def add(field_id, value, description=""):
        if value:
            values.append({
                "field_id": field_id,
                "description": description,
                "page": 1,
                "value": str(value)
            })

    def add_check(field_id, checked=True, description=""):
        values.append({
            "field_id": field_id,
            "description": description,
            "page": 1,
            "value": "/Yes" if checked else "/Off"
        })

    # ── Title ─────────────────────────────────────────────────────────
    title = dossier.get("invention_title", "")
    if title:
        # USPTO truncates at 500 chars
        add("TITLE OF THE INVENTION 500 characters maxRow1", title[:500], "Invention title")

    # ── Inventors (up to 5 rows on page 1) ─────────────────────────────
    inventors = dossier.get("inventors", [])
    row_suffixes = ["Row1", "Row2", "Row3", "Row4", "Row5"]

    for i, inv in enumerate(inventors[:5]):
        suffix = row_suffixes[i]
        name = inv.get("name", "")
        given, family = parse_name(name)
        residence = inv.get("residence", "")

        add(f"Given Name first and middle if any{suffix}", given, f"Inventor {i+1} given name")
        add(f"Family Name or Surname{suffix}", family, f"Inventor {i+1} family name")
        add(f"Residence City and either State or Foreign Country{suffix}",
            residence, f"Inventor {i+1} residence")

    if len(inventors) > 5:
        add("Additional inventors are being named on the",
            f"See attached additional inventors sheet ({len(inventors) - 5} more)",
            "Additional inventors note")

    # ── Correspondence Address ─────────────────────────────────────────
    corr = dossier.get("correspondence", {})
    if isinstance(corr, dict):
        add("Firm or Individual Name", corr.get("name", ""), "Correspondence name")
        add("Address", corr.get("address", ""), "Street address")
        add("City", corr.get("city", ""), "City")
        add("State", corr.get("state", ""), "State")
        add("zip code", corr.get("zip", ""), "ZIP code")
        add("Country", corr.get("country", "US"), "Country")
        add("Telephone_2", corr.get("telephone", ""), "Telephone")
        add("Email_2", corr.get("email", ""), "Email")
    elif isinstance(corr, str) and corr:
        # Plain string address — put in address field
        add("Address", corr, "Correspondence address")

    # ── Document Enclosures ────────────────────────────────────────────
    if spec_pages > 0:
        add("Number of Pages", str(spec_pages), "Specification page count")
        # Mark specification checkbox
        values.append({
            "field_id": "Specification eg description of the invention",
            "description": "Specification included checkbox",
            "page": 1,
            "value": "/Yes"
        })

    if drawing_sheets > 0:
        add("Number of Sheets", str(drawing_sheets), "Drawing sheets count")
        values.append({
            "field_id": "Drawings",
            "description": "Drawings included checkbox",
            "page": 1,
            "value": "/Yes"
        })

    # ── Entity Status & Fee ────────────────────────────────────────────
    entity = (dossier.get("entity_status") or "").lower().strip()
    fee = ENTITY_FEES.get(entity, "")
    if fee:
        add("TOTAL FEE AMOUNT", f"${fee} (VERIFY at fees.uspto.gov)", "Filing fee — verify before filing")

    entity_checkbox = ENTITY_CHECKBOXES.get(entity)
    if entity_checkbox:
        values.append({
            "field_id": entity_checkbox,
            "description": f"{entity.title()} entity status",
            "page": 1,
            "value": "/Yes"
        })

    # ── Government Interest ────────────────────────────────────────────
    gov_interest = dossier.get("government_interest")
    if gov_interest and gov_interest not in (False, "no", "none", "n/a", ""):
        add("Yes the invention was made by an agency of the US Government The US Government agency name is",
            str(gov_interest), "Government agency name")
    else:
        # Check "No" box
        values.append({
            "field_id": "No",
            "description": "No government interest",
            "page": 2,
            "value": "/Yes"
        })

    # ── Signature Block (page 2) ───────────────────────────────────────
    # Always pre-fill today's date; leave signature blank for human
    values.append({
        "field_id": "DATE",
        "description": "Date signed",
        "page": 2,
        "value": date.today().strftime("%m/%d/%Y")
    })

    # Pre-fill typed name from first inventor
    if inventors:
        values.append({
            "field_id": "TYPED OR PRINTED NAME",
            "description": "Typed name of signatory",
            "page": 2,
            "value": inventors[0].get("name", "")
        })

    # Docket number (optional — use invention title slug)
    if title:
        slug = title[:20].upper().replace(" ", "-")
        values.append({
            "field_id": "DOCKET NUMBER",
            "description": "Internal docket number",
            "page": 2,
            "value": f"PC-{slug}"
        })

    return values


def fill_form(sb16_path: Path, output_path: Path, field_values: list[dict], dry_run: bool = False):
    """Call fill_fillable_fields.py logic directly."""
    try:
        from pypdf import PdfReader, PdfWriter
        from pypdf.generic import NameObject, ArrayObject, NumberObject, BooleanObject, TextStringObject

        reader = PdfReader(str(sb16_path))
        writer = PdfWriter()
        writer.append(reader)

        # Build field_values dict keyed by field_id
        fv_map = {fv["field_id"]: fv["value"] for fv in field_values}

        filled = 0
        skipped = 0

        for page in writer.pages:
            if "/Annots" not in page:
                continue
            for annot in page["/Annots"]:
                annot_obj = annot.get_object()
                if annot_obj.get("/Subtype") == "/Widget":
                    field_name = annot_obj.get("/T")
                    if field_name and str(field_name) in fv_map:
                        value = fv_map[str(field_name)]
                        field_type = annot_obj.get("/FT")

                        if str(field_type) == "/Tx":  # Text field
                            annot_obj.update({
                                NameObject("/V"): TextStringObject(value)
                            })
                            # Update appearance
                            if "/AP" in annot_obj:
                                del annot_obj["/AP"]
                        elif str(field_type) == "/Btn":  # Checkbox
                            if value in ("/Yes", "/On"):
                                annot_obj.update({
                                    NameObject("/V"): NameObject("/Yes"),
                                    NameObject("/AS"): NameObject("/Yes"),
                                })
                            else:
                                annot_obj.update({
                                    NameObject("/V"): NameObject("/Off"),
                                    NameObject("/AS"): NameObject("/Off"),
                                })
                        filled += 1
                    else:
                        skipped += 1

        if not dry_run:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "wb") as f:
                writer.write(f)
            print(f"✅  SB/16 filled: {output_path}")
            print(f"   Fields populated: {filled}")
            print(f"   Fields left blank: {skipped}")
            print(f"\n⚠️  REQUIRED MANUAL STEPS:")
            print(f"   1. Open {output_path} and verify all fields")
            print(f"   2. Sign the form (field: 'signature' on page 2)")
            print(f"   3. Verify the filing fee at fees.uspto.gov")
            print(f"   4. Confirm entity status before filing")
        else:
            print(f"\n📋 DRY RUN — Fields that would be filled ({filled}):")
            for fv in field_values:
                print(f"   [{fv.get('page',1)}] {fv['field_id'][:50]:50s} = {fv['value'][:60]}")

    except ImportError:
        print("❌  pypdf not installed. Run: pip install pypdf --break-system-packages")
        sys.exit(1)
    except Exception as e:
        print(f"❌  Error filling form: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Fill USPTO SB/16 from patent dossier")
    parser.add_argument("--dry-run", action="store_true", help="Show fields without writing")
    parser.add_argument("--sb16", type=Path, help="Path to SB/16 PDF (default: auto-locate)")
    parser.add_argument("--out", type=Path, help="Output path for filled PDF")
    parser.add_argument("--spec-pages", type=int, default=0, help="Page count of specification PDF")
    parser.add_argument("--drawing-sheets", type=int, default=0, help="Number of drawing sheets")
    args = parser.parse_args()

    # Load dossier
    dossier = load_dossier()

    # Locate SB/16
    sb16_path = args.sb16 or find_sb16()

    # Output path
    title_slug = (dossier.get("invention_title") or "patent").replace(" ", "_")[:30]
    out_path = args.out or Path(f"patent_dossier/USPTO_SB16_FILLED_{title_slug}.pdf")

    # Print summary
    title = dossier.get("invention_title", "(untitled)")
    inventors = dossier.get("inventors", [])
    entity = dossier.get("entity_status", "UNKNOWN")

    print("\n═══════════════════════════════════════════════════════")
    print("  PATENT COPILOT — SB/16 FORM FILLER")
    print("═══════════════════════════════════════════════════════")
    print(f"  Invention: {title}")
    print(f"  Inventors: {len(inventors)} recorded")
    print(f"  Entity:    {entity}")
    print(f"  SB/16 form: {sb16_path}")
    print(f"  Output:    {out_path}")
    print("═══════════════════════════════════════════════════════\n")

    # Validate minimum required data
    errors = []
    if not title:
        errors.append("invention_title not set in dossier")
    if not inventors:
        errors.append("No inventors in dossier")
    else:
        for i, inv in enumerate(inventors):
            if not inv.get("residence"):
                errors.append(f"Inventor {inv.get('name','#'+str(i))} missing residence (required for cover sheet)")

    if errors:
        print("❌  Cannot fill SB/16 — missing required data:")
        for e in errors:
            print(f"   • {e}")
        print("\nFix these in the dossier first:")
        print("  python scripts/dossier.py set invention_title 'My Invention'")
        print("  # Edit dossier.json to add inventor residence fields")
        sys.exit(1)

    # Build field values
    field_values = build_field_values(dossier, args.spec_pages, args.drawing_sheets)

    # Fill the form
    fill_form(sb16_path, out_path, field_values, dry_run=args.dry_run)

    if not args.dry_run:
        print(f"\n📋 WHAT TO DO WITH THIS FILE:")
        print(f"   1. Open: {out_path}")
        print(f"   2. Review every pre-filled field for accuracy")
        print(f"   3. Add your handwritten or digital signature on page 2")
        print(f"   4. Verify the current filing fee at fees.uspto.gov")
        print(f"   5. Upload to Patent Center: https://patentcenter.uspto.gov")
        print(f"      File → New application → Provisional → Upload this PDF as cover sheet\n")


if __name__ == "__main__":
    main()
