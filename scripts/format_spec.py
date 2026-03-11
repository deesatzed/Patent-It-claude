#!/usr/bin/env python3
"""
Patent Copilot — USPTO-Compliant Specification Formatter
Converts patent_dossier/07_provisional_draft_v*.md into a properly
formatted PDF meeting USPTO requirements for Patent Center upload.

USPTO Specification Format Requirements:
  - Paper: 8.5" x 11" (letter), portrait
  - Margins: 1" top, 1" bottom, 1" left (binding), 0.75" right
  - Font: 12pt minimum, Times New Roman or Arial
  - Line spacing: 1.5x or double-spaced
  - Page numbers: top-right or bottom-center, starting at 1
  - Line numbers: not required for provisionals but helpful
  - Headers: each page should have abbreviated title
  - No color required; black & white is fine

Usage:
    python scripts/format_spec.py                       # auto-find latest draft
    python scripts/format_spec.py path/to/draft.md      # specify input
    python scripts/format_spec.py --out output.pdf      # specify output
    python scripts/format_spec.py --check               # check compliance only

Requirements:
    pip install reportlab markdown --break-system-packages
"""

import sys
import re
import argparse
from pathlib import Path
from datetime import date

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import inch
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, PageBreak,
        HRFlowable, KeepTogether
    )
    from reportlab.lib import colors
    from reportlab.pdfgen import canvas
except ImportError:
    print("❌  reportlab not installed.")
    print("    Run: pip install reportlab --break-system-packages")
    sys.exit(1)

DOSSIER_DIR = Path("patent_dossier")

# ── Page layout constants (USPTO spec) ────────────────────────────────────────
PAGE_WIDTH, PAGE_HEIGHT = letter
MARGIN_LEFT   = 1.0 * inch   # binding side
MARGIN_RIGHT  = 0.75 * inch
MARGIN_TOP    = 1.0 * inch
MARGIN_BOTTOM = 1.0 * inch
USABLE_WIDTH  = PAGE_WIDTH - MARGIN_LEFT - MARGIN_RIGHT

# ── Fonts & sizes ─────────────────────────────────────────────────────────────
FONT_BODY   = "Times-Roman"
FONT_BOLD   = "Times-Bold"
FONT_ITALIC = "Times-Italic"
FONT_SIZE   = 12
LINE_SPACE  = 18   # 1.5x line spacing for 12pt


def find_latest_draft() -> Path:
    drafts = sorted(DOSSIER_DIR.glob("07_provisional_draft_v*.md"))
    if drafts:
        return drafts[-1]
    # Fallback to unversioned
    fallback = DOSSIER_DIR / "07_provisional_draft.md"
    if fallback.exists():
        return fallback
    return None


def load_dossier_meta() -> dict:
    dossier_file = DOSSIER_DIR / "dossier.json"
    if dossier_file.exists():
        import json
        with open(dossier_file) as f:
            return json.load(f)
    return {}


def build_styles() -> dict:
    """Build USPTO-compliant paragraph styles."""
    base = getSampleStyleSheet()

    styles = {}

    # Body text
    styles["body"] = ParagraphStyle(
        "body",
        fontName=FONT_BODY,
        fontSize=FONT_SIZE,
        leading=LINE_SPACE,
        spaceAfter=6,
        alignment=TA_JUSTIFY,
    )

    # Section heading (H2 equivalent)
    styles["h1"] = ParagraphStyle(
        "h1",
        fontName=FONT_BOLD,
        fontSize=14,
        leading=20,
        spaceBefore=18,
        spaceAfter=6,
        alignment=TA_LEFT,
        textColor=colors.black,
    )

    # Sub-heading (H3)
    styles["h2"] = ParagraphStyle(
        "h2",
        fontName=FONT_BOLD,
        fontSize=FONT_SIZE,
        leading=LINE_SPACE,
        spaceBefore=12,
        spaceAfter=4,
        alignment=TA_LEFT,
    )

    # Sub-sub-heading (H4)
    styles["h3"] = ParagraphStyle(
        "h3",
        fontName=FONT_BOLD,
        fontSize=FONT_SIZE,
        leading=LINE_SPACE,
        spaceBefore=8,
        spaceAfter=2,
        alignment=TA_LEFT,
        leftIndent=18,
    )

    # Title page — invention title
    styles["title"] = ParagraphStyle(
        "title",
        fontName=FONT_BOLD,
        fontSize=18,
        leading=24,
        spaceBefore=0,
        spaceAfter=12,
        alignment=TA_CENTER,
    )

    # Title page — subtitle
    styles["subtitle"] = ParagraphStyle(
        "subtitle",
        fontName=FONT_BODY,
        fontSize=FONT_SIZE,
        leading=LINE_SPACE,
        spaceAfter=6,
        alignment=TA_CENTER,
    )

    # Indented (for informal claim statements, examples)
    styles["indented"] = ParagraphStyle(
        "indented",
        fontName=FONT_BODY,
        fontSize=FONT_SIZE,
        leading=LINE_SPACE,
        spaceAfter=4,
        leftIndent=36,
        alignment=TA_JUSTIFY,
    )

    # Notice / warning box style
    styles["notice"] = ParagraphStyle(
        "notice",
        fontName=FONT_ITALIC,
        fontSize=11,
        leading=16,
        spaceBefore=6,
        spaceAfter=6,
        leftIndent=18,
        rightIndent=18,
        textColor=colors.HexColor("#333333"),
        alignment=TA_LEFT,
    )

    # Code / monospace
    styles["code"] = ParagraphStyle(
        "code",
        fontName="Courier",
        fontSize=10,
        leading=14,
        spaceAfter=4,
        leftIndent=36,
        alignment=TA_LEFT,
    )

    return styles


class NumberedCanvas(canvas.Canvas):
    """Canvas subclass that adds page numbers and running header."""

    def __init__(self, *args, title="", **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []
        self._title = title[:60] if title else ""

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_header_footer(self, page_count):
        page_num = self._saved_page_states.index(
            {k: v for k, v in self.__dict__.items() if k in self._saved_page_states[0]}
        ) if False else self._pageNumber

        self.saveState()

        # Header — abbreviated title (skip first page = title page)
        if page_num > 1 and self._title:
            self.setFont("Times-Roman", 9)
            self.setFillColor(colors.HexColor("#555555"))
            self.drawString(
                MARGIN_LEFT,
                PAGE_HEIGHT - 0.6 * inch,
                f"PROVISIONAL PATENT APPLICATION -- {self._title.upper()}"
            )
            # Header line
            self.setStrokeColor(colors.HexColor("#888888"))
            self.setLineWidth(0.5)
            self.line(MARGIN_LEFT, PAGE_HEIGHT - 0.65 * inch,
                      PAGE_WIDTH - MARGIN_RIGHT, PAGE_HEIGHT - 0.65 * inch)

        # Page number — bottom center
        self.setFont("Times-Roman", 9)
        self.setFillColor(colors.black)
        self.drawCentredString(
            PAGE_WIDTH / 2,
            0.55 * inch,
            f"- {page_num} -"
        )

        self.restoreState()


def markdown_to_flowables(md_text: str, styles: dict) -> list:
    """Convert markdown to ReportLab flowables with USPTO-appropriate formatting."""
    flowables = []
    lines = md_text.split("\n")
    i = 0

    # Track whether we're in an informal claims block
    in_claims_block = False
    in_code_block = False
    code_buffer = []

    while i < len(lines):
        line = lines[i]

        # ── Code block ────────────────────────────────────────────────
        if line.strip().startswith("```"):
            if in_code_block:
                # End code block
                in_code_block = False
                if code_buffer:
                    for code_line in code_buffer:
                        safe = sanitize_unicode(code_line).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                        flowables.append(Paragraph(safe or "&nbsp;", styles["code"]))
                    code_buffer = []
                flowables.append(Spacer(1, 4))
            else:
                in_code_block = True
            i += 1
            continue

        if in_code_block:
            code_buffer.append(line)
            i += 1
            continue

        # ── Empty line ────────────────────────────────────────────────
        if not line.strip():
            flowables.append(Spacer(1, 6))
            i += 1
            continue

        # ── HR ────────────────────────────────────────────────────────
        if re.match(r'^[-─═]{3,}$', line.strip()):
            flowables.append(HRFlowable(width="100%", thickness=0.5,
                                         color=colors.HexColor("#888888"),
                                         spaceAfter=6, spaceBefore=6))
            i += 1
            continue

        # ── Headings ─────────────────────────────────────────────────
        h1_match = re.match(r'^# (.+)', line)
        h2_match = re.match(r'^## (.+)', line)
        h3_match = re.match(r'^### (.+)', line)
        h4_match = re.match(r'^#### (.+)', line)

        if h1_match:
            text = h1_match.group(1).strip()
            # Check if this is the main title (first H1)
            flowables.append(Paragraph(escape_xml(sanitize_unicode(text)), styles["h1"]))
            i += 1
            continue

        if h2_match:
            text = h2_match.group(1).strip()
            # Detect informal claims section
            if "INTERNAL DRAFTING AID" in text.upper() or "NOT FORMAL CLAIMS" in text.upper():
                in_claims_block = True
            flowables.append(Paragraph(escape_xml(sanitize_unicode(text)), styles["h2"]))
            i += 1
            continue

        if h3_match:
            text = h3_match.group(1).strip()
            flowables.append(Paragraph(escape_xml(sanitize_unicode(text)), styles["h3"]))
            i += 1
            continue

        if h4_match:
            text = h4_match.group(1).strip()
            flowables.append(Paragraph(f"<b>{escape_xml(sanitize_unicode(text))}</b>", styles["body"]))
            i += 1
            continue

        # ── Notice/Warning lines ──────────────────────────────────────
        if line.strip().startswith("⚠️") or "ATTORNEY REVIEW" in line.upper():
            flowables.append(Paragraph(escape_xml(sanitize_unicode(line.strip())), styles["notice"]))
            i += 1
            continue

        # ── Bullet lists ─────────────────────────────────────────────
        bullet_match = re.match(r'^(\s*)[-•*] (.+)', line)
        if bullet_match:
            indent = len(bullet_match.group(1))
            text = bullet_match.group(2)
            left = 36 + indent * 12
            style = ParagraphStyle(
                "bullet_inline",
                parent=styles["body"],
                leftIndent=left,
                firstLineIndent=-12,
                spaceAfter=3,
            )
            flowables.append(Paragraph(f"• {format_inline(escape_xml(sanitize_unicode(text)))}", style))
            i += 1
            continue

        # ── Numbered lists ────────────────────────────────────────────
        num_match = re.match(r'^(\s*)(\d+)\. (.+)', line)
        if num_match:
            indent = len(num_match.group(1))
            num = num_match.group(2)
            text = num_match.group(3)
            left = 36 + indent * 12
            style = ParagraphStyle(
                "numbered_inline",
                parent=styles["body"],
                leftIndent=left,
                firstLineIndent=-18,
                spaceAfter=3,
            )
            # Use claims block style for informal claim statements
            if in_claims_block:
                style = ParagraphStyle(
                    "claim_inline",
                    parent=styles["indented"],
                    leftIndent=left + 18,
                    firstLineIndent=-18,
                    spaceAfter=6,
                )
            flowables.append(Paragraph(f"{num}. {format_inline(escape_xml(sanitize_unicode(text)))}", style))
            i += 1
            continue

        # ── Table rows (| col | col | syntax) ────────────────────────
        if line.strip().startswith("|") and line.strip().endswith("|"):
            # Simple table rendering — output as formatted text
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if all(re.match(r'^[-: ]+$', c) for c in cells if c):
                i += 1
                continue  # Skip separator rows
            row_text = "  |  ".join(escape_xml(sanitize_unicode(c)) for c in cells if c)
            if row_text:
                flowables.append(Paragraph(row_text, styles["code"]))
            i += 1
            continue

        # ── Regular paragraph ─────────────────────────────────────────
        # Accumulate consecutive non-special lines into a paragraph
        para_lines = [line]
        while i + 1 < len(lines):
            next_line = lines[i + 1]
            if (not next_line.strip() or
                    next_line.startswith("#") or
                    next_line.startswith("```") or
                    re.match(r'^[-•*] ', next_line) or
                    re.match(r'^\d+\. ', next_line) or
                    next_line.strip().startswith("|") or
                    re.match(r'^[-─═]{3,}$', next_line.strip())):
                break
            para_lines.append(next_line)
            i += 1

        para_text = " ".join(para_lines)
        style = styles["indented"] if in_claims_block else styles["body"]
        flowables.append(Paragraph(format_inline(escape_xml(sanitize_unicode(para_text))), style))
        i += 1

    return flowables


def sanitize_unicode(text: str) -> str:
    """Replace Unicode math/science glyphs with ASCII equivalents for ReportLab.

    ReportLab's built-in Times-Roman only covers basic Latin. All Greek,
    math symbols, combining marks, subscripts, superscripts, and emoji
    must be converted to ASCII representations.
    """
    # First: handle combining characters (U+0302 = combining circumflex ^)
    # These appear AFTER the base char: "F\u0302" renders as F-hat
    text = re.sub(r'(.)\u0302', r'\1_hat', text)   # F̂ -> F_hat
    text = re.sub(r'(.)\u0303', r'\1_tilde', text)  # combining tilde
    text = re.sub(r'(.)\u0304', r'\1_bar', text)    # combining macron
    text = re.sub(r'(.)\u0307', r'\1_dot', text)    # combining dot above
    text = re.sub(r'(.)\u0308', r'\1_uml', text)    # combining diaeresis

    replacements = {
        # Subscripts
        "\u2080": "_0", "\u2081": "_1", "\u2082": "_2", "\u2083": "_3",
        "\u2084": "_4", "\u2085": "_5", "\u2086": "_6", "\u2087": "_7",
        "\u2088": "_8", "\u2089": "_9",
        "\u2096": "_k", "\u2098": "_m", "\u2099": "_n", "\u2093": "_x",
        "\u1d62": "_i", "\u2c7c": "_j",
        # Superscripts
        "\u2070": "^0", "\u00b9": "^1", "\u00b2": "^2", "\u00b3": "^3",
        "\u2074": "^4", "\u2075": "^5", "\u2076": "^6", "\u2077": "^7",
        "\u2078": "^8", "\u2079": "^9",
        "\u207b": "^-", "\u207a": "^+", "\u207f": "^n", "\u1d50": "^m",
        # Modifier letters (superscript-like)
        "\u1d38": "^L", "\u1d3a": "^N", "\u1d40": "^T",
        # Greek lowercase
        "\u03b1": "alpha", "\u03b2": "beta", "\u03b3": "gamma",
        "\u03b4": "delta", "\u03b5": "epsilon", "\u03b6": "zeta",
        "\u03b7": "eta", "\u03b8": "theta", "\u03b9": "iota",
        "\u03ba": "kappa", "\u03bb": "lambda", "\u03bc": "mu",
        "\u03bd": "nu", "\u03be": "xi", "\u03c0": "pi",
        "\u03c1": "rho", "\u03c3": "sigma", "\u03c4": "tau",
        "\u03c5": "upsilon", "\u03c6": "phi", "\u03c7": "chi",
        "\u03c8": "psi", "\u03c9": "omega",
        # Greek uppercase
        "\u0393": "Gamma", "\u0394": "Delta", "\u0398": "Theta",
        "\u039b": "Lambda", "\u039e": "Xi", "\u03a0": "Pi",
        "\u03a3": "Sum", "\u03a6": "Phi", "\u03a8": "Psi",
        "\u03a9": "Omega",
        # Math operators and relations
        "\u2265": ">=", "\u2264": "<=", "\u2248": "~=", "\u2261": "===",
        "\u2260": "!=", "\u221e": "inf",
        "\u2208": " in ", "\u2209": " not in ",
        "\u2202": "d",      # partial derivative
        "\u221a": "sqrt",   # square root
        "\u222b": "integral",
        "\u2211": "Sum",    # summation
        "\u220f": "Prod",   # product
        # Double-struck (blackboard bold)
        "\u211d": "R", "\u2124": "Z", "\u2115": "N", "\u2102": "C",
        "\u211a": "Q",
        # Angle brackets
        "\u27e8": "<", "\u27e9": ">",
        "\u2329": "<", "\u232a": ">",
        "\u27ea": "<<", "\u27eb": ">>",
        # Miscellaneous math
        "\u2016": "||",     # double vertical line (norm)
        "\u00b1": "+/-",    # plus-minus
        "\u2213": "-/+",    # minus-plus
        "\u00d7": "x",      # multiplication sign
        "\u00b7": ".",       # middle dot
        "\u22c5": ".",       # dot operator
        "\u2192": "->",     # right arrow
        "\u2190": "<-",     # left arrow
        "\u21d2": "=>",     # double right arrow
        "\u2014": " -- ",   # em dash
        "\u2013": " - ",    # en dash
        "\u2018": "'", "\u2019": "'",   # smart quotes
        "\u201c": '"', "\u201d": '"',
        # Emoji and symbols that appear in patent text
        "\u26a0": "[!]",    # warning sign (⚠)
        "\ufe0f": "",       # variation selector (invisible, strip it)
        "\u2696": "",       # scales of justice
        "\u2705": "[OK]",   # check mark
        "\u274c": "[X]",    # cross mark
        "\u2b50": "[*]",    # star
    }
    for uni, ascii_eq in replacements.items():
        text = text.replace(uni, ascii_eq)

    # Final safety net: replace any remaining non-ASCII with '?'
    # so ReportLab never encounters a glyph it can't render
    cleaned = []
    for ch in text:
        if ord(ch) < 128:
            cleaned.append(ch)
        else:
            cleaned.append("?")
    return "".join(cleaned)


def escape_xml(text: str) -> str:
    """Escape special XML chars for ReportLab."""
    return (text
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;"))


def format_inline(text: str) -> str:
    """Convert inline markdown bold/italic to ReportLab XML.

    IMPORTANT: Call escape_xml() BEFORE this function, not after.
    This function produces ReportLab XML tags (<b>, <i>, <font>) that must NOT be escaped.
    """
    # Bold **text**
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    # Italic *text*
    text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
    # Code `text`
    text = re.sub(r'`(.+?)`', r'<font name="Courier">\1</font>', text)
    return text


def build_title_page(title: str, inventors: list, styles: dict) -> list:
    """Build the title page flowables."""
    flowables = []
    flowables.append(Spacer(1, 1.5 * inch))

    flowables.append(Paragraph("PROVISIONAL PATENT APPLICATION", styles["subtitle"]))
    flowables.append(Spacer(1, 0.3 * inch))
    flowables.append(Paragraph(title.upper(), styles["title"]))
    flowables.append(Spacer(1, 0.5 * inch))

    flowables.append(HRFlowable(width="60%", thickness=1, color=colors.black,
                                 spaceAfter=0.3 * inch))

    if inventors:
        flowables.append(Paragraph("<b>INVENTORS</b>", styles["subtitle"]))
        for inv in inventors:
            name = inv.get("name", "")
            residence = inv.get("residence", "")
            flowables.append(Paragraph(f"{name} -- {residence}", styles["subtitle"]))
        flowables.append(Spacer(1, 0.3 * inch))

    flowables.append(Paragraph(f"Date of Preparation: {date.today().strftime('%B %d, %Y')}",
                                styles["subtitle"]))
    flowables.append(Spacer(1, 0.3 * inch))

    notice = ("[!] PROVISIONAL PATENT APPLICATION -- NOT FOR PUBLICATION. "
              "This application has not been examined and does not grant patent rights. "
              "A nonprovisional application must be filed within 12 months of the provisional "
              "filing date to claim priority benefit.")
    flowables.append(Paragraph(notice, styles["notice"]))

    flowables.append(PageBreak())
    return flowables


def format_spec(input_path: Path, output_path: Path, dossier_meta: dict, check_only: bool = False):
    """Main formatting function."""

    md_text = input_path.read_text(encoding="utf-8")

    # Count lines and estimate pages
    word_count = len(md_text.split())
    est_pages = max(1, word_count // 400)  # rough: ~400 words/page at 12pt double-spaced

    print(f"\n📄 Input: {input_path}")
    print(f"   Words: {word_count:,}")
    print(f"   Estimated pages: ~{est_pages}")

    # ── Compliance check ──────────────────────────────────────────────
    issues = []
    sections = {
        "FIELD":        re.search(r'## FIELD', md_text, re.I),
        "BACKGROUND":   re.search(r'## BACKGROUND', md_text, re.I),
        "SUMMARY":      re.search(r'## SUMMARY', md_text, re.I),
        "DESCRIPTION":  re.search(r'## DETAILED', md_text, re.I),
        "EXAMPLES":     re.search(r'## EXAMPLE', md_text, re.I),
    }
    for sec, match in sections.items():
        if not match:
            issues.append(f"Missing required section: {sec}")

    if issues:
        print(f"\n⚠️  Compliance issues ({len(issues)}):")
        for issue in issues:
            print(f"   • {issue}")
        if check_only:
            return

    if check_only:
        print("✅  Compliance check passed.")
        return

    # ── Build PDF ────────────────────────────────────────────────────
    title = dossier_meta.get("invention_title", "PROVISIONAL PATENT APPLICATION")
    inventors = dossier_meta.get("inventors", [])

    output_path.parent.mkdir(parents=True, exist_ok=True)

    styles = build_styles()
    story = []

    # Title page
    story.extend(build_title_page(title, inventors, styles))

    # Main specification content
    story.extend(markdown_to_flowables(md_text, styles))

    # Build document with page numbers
    def make_canvas(filename, **kwargs):
        return NumberedCanvas(filename, title=title, **kwargs)

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        leftMargin=MARGIN_LEFT,
        rightMargin=MARGIN_RIGHT,
        topMargin=MARGIN_TOP,
        bottomMargin=MARGIN_BOTTOM,
        title=title,
        author="Patent Copilot",
        subject="Provisional Patent Application",
    )

    doc.build(story, canvasmaker=make_canvas)

    # Report
    from pypdf import PdfReader
    reader = PdfReader(str(output_path))
    actual_pages = len(reader.pages)

    print(f"\n✅  Specification PDF generated:")
    print(f"   Output: {output_path}")
    print(f"   Pages:  {actual_pages}")
    print(f"   Size:   {output_path.stat().st_size / 1024:.1f} KB")
    print(f"\n📋 USPTO FORMAT COMPLIANCE:")
    print(f"   ✅  Paper: 8.5\" × 11\" (Letter)")
    print(f"   ✅  Margins: 1\" top/bottom/left, 0.75\" right")
    print(f"   ✅  Font: Times-Roman 12pt")
    print(f"   ✅  Page numbers: centered footer")
    print(f"   ✅  Running header with abbreviated title")
    print(f"\n⚠️  BEFORE UPLOADING:")
    print(f"   • Verify all technical content is accurate")
    print(f"   • Confirm inventors match the cover sheet")
    print(f"   • Check that all figures referenced in text are included")
    print(f"   • Upload at: https://patentcenter.uspto.gov\n")

    return actual_pages


def main():
    parser = argparse.ArgumentParser(description="Format provisional spec as USPTO-compliant PDF")
    parser.add_argument("input", nargs="?", type=Path, help="Input .md file (default: latest draft)")
    parser.add_argument("--out", type=Path, help="Output PDF path")
    parser.add_argument("--check", action="store_true", help="Check compliance only, don't generate")
    args = parser.parse_args()

    input_path = args.input or find_latest_draft()
    if not input_path or not input_path.exists():
        print("❌  No draft found.")
        print("    Run /patent:draft first, or specify path: python scripts/format_spec.py path/to/draft.md")
        sys.exit(1)

    dossier_meta = load_dossier_meta()
    title = dossier_meta.get("invention_title", "patent")
    slug = title.replace(" ", "_")[:30]

    out_path = args.out or Path(f"patent_dossier/USPTO_Specification_{slug}.pdf")

    format_spec(input_path, out_path, dossier_meta, check_only=args.check)


if __name__ == "__main__":
    main()
