#!/usr/bin/env python3
"""
Patent Copilot — Dossier State Engine
Manages patent_dossier/dossier.json as the single source of truth
for all patent copilot sessions.

Usage:
    python scripts/dossier.py status          — print session summary for Claude
    python scripts/dossier.py init            — create a new dossier
    python scripts/dossier.py set KEY VALUE   — set a top-level field
    python scripts/dossier.py append KEY VAL  — append to a list field
    python scripts/dossier.py phase PHASE complete  — mark a phase done
    python scripts/dossier.py flag MSG        — add an attorney flag
    python scripts/dossier.py deadline NAME DATE DESC  — add a deadline
    python scripts/dossier.py issue SEV MSG   — add a red-team issue (critical|important|optional)
    python scripts/dossier.py export          — write human-readable summary to dossier_summary.md
    python scripts/dossier.py validate        — check for required fields and flag missing items
"""

import json
import sys
import os
from datetime import datetime, date
from pathlib import Path
from typing import Any

DOSSIER_DIR = Path("patent_dossier")
DOSSIER_FILE = DOSSIER_DIR / "dossier.json"

# Bug 1 fix: Key aliases so short names map to actual dossier keys
KEY_ALIASES = {
    "title": "invention_title",
    "entity": "entity_status",
    "viability": "contrarian_viability",
}

EMPTY_DOSSIER: dict[str, Any] = {
    "meta": {
        "created": None,
        "last_updated": None,
        "version": "1.0",
        "schema": "patent-copilot-v1"
    },
    "invention_title": None,
    "entity_status": None,           # large | small | micro
    "inventors": [],                 # [{name, residence, contribution, employer}]
    "employer_info": None,           # string description of any employment situation
    "problem_addressed": None,
    "existing_alternatives": [],
    "novel_concepts": [],
    "core_embodiments": [],
    "variations": [],
    "optional_features": [],
    "use_cases": [],
    "technical_details": None,
    "best_mode": None,
    "glossary": {},
    "public_disclosures": [],        # [{date, type, description, url}]
    "drawings": [],                  # [{figure, title, description, required}]
    "open_questions": [],
    "attorney_flags": [],
    "red_team_issues": {
        "critical": [],
        "important": [],
        "optional": []
    },
    "support_matrix": {},            # {concept: {described, example, breadth_ok, enablement_risk}}
    "prior_art": [],                 # [{title, number, date, teaches, delta, threat, type, url}]
    "contrarian_viability": None,    # STRONG | VIABLE_WITH_WORK | WEAK | DO_NOT_FILE
    "contrarian_findings": [],       # [{dimension, severity, criticism, mitigation, post_mitigation}]
    "expansion_ideas": [],           # [{title, method, relationship, worthiness, priority, description}]
    "phase_status": {
        "0_intake": "not_started",
        "1_interview": "not_started",
        "2_inventorship": "not_started",
        "3_disclosure": "not_started",
        "4_prior_art": "not_started",
        "5_draft": "not_started",
        "6_figures": "not_started",
        "7_enablement": "not_started",
        "8_redteam": "not_started",
        "9_packet": "not_started",
        "10_final": "not_started"
    },
    "deadlines": {},                 # {name: {date, description, critical}}
    "filing_checklist": {
        "specification": False,
        "drawings": False,
        "cover_sheet_info": False,
        "inventor_names": False,
        "inventor_residences": False,
        "title_consistent": False,
        "correspondence_address": False,
        "entity_status_confirmed": False,
        "fee_verified": False,
        "government_interest_checked": False,
        "pdfs_ready": False
    }
}


def _load() -> dict:
    if not DOSSIER_FILE.exists():
        return {}
    with open(DOSSIER_FILE) as f:
        return json.load(f)


def _save(d: dict):
    DOSSIER_DIR.mkdir(exist_ok=True)
    d["meta"]["last_updated"] = datetime.now().isoformat()
    with open(DOSSIER_FILE, "w") as f:
        json.dump(d, f, indent=2, default=str)


def _now_iso() -> str:
    return datetime.now().isoformat()


def cmd_init():
    if DOSSIER_FILE.exists():
        print(f"⚠️  Dossier already exists at {DOSSIER_FILE}")
        print("    Use 'set', 'append', or 'phase' commands to update it.")
        print("    To start over, delete patent_dossier/dossier.json manually.")
        return
    d = dict(EMPTY_DOSSIER)
    d["meta"]["created"] = _now_iso()
    d["meta"]["last_updated"] = _now_iso()
    _save(d)
    print(f"✅  New patent dossier created at {DOSSIER_FILE}")
    print("    Run: python scripts/dossier.py status")


def cmd_status():
    if not DOSSIER_FILE.exists():
        print("❌  No dossier found. Run: python scripts/dossier.py init")
        return

    d = _load()
    print("\n" + "═" * 60)
    print("  PATENT COPILOT — SESSION BRIEF")
    print("═" * 60)

    title = d.get("invention_title") or "(untitled)"
    print(f"\n📋 Invention: {title}")
    print(f"   Last updated: {d['meta'].get('last_updated', 'unknown')}")

    # Entity
    entity = d.get("entity_status") or "NOT SET"
    print(f"   Entity status: {entity}")

    # Inventors
    inventors = d.get("inventors", [])
    if inventors:
        print(f"\n👥 Inventors ({len(inventors)}):")
        for inv in inventors:
            # Bug 3 fix: handle inventor stored as plain string
            if isinstance(inv, str):
                print(f"   • {inv}")
                continue
            name = inv.get("name", "?")
            res = inv.get("residence", "?")
            contrib = inv.get("contribution", "?")
            employer = inv.get("employer")
            flag = " ⚠️ EMPLOYER" if employer else ""
            print(f"   • {name} ({res}): {contrib}{flag}")
    else:
        print("\n👥 Inventors: NONE RECORDED")

    # Phase status
    phases = d.get("phase_status", {})
    print(f"\n📊 Phase Status:")
    phase_labels = {
        "0_intake": "Phase 0 — Intake",
        "1_interview": "Phase 1 — Interview",
        "2_inventorship": "Phase 2 — Inventorship",
        "3_disclosure": "Phase 3 — Disclosure",
        "4_prior_art": "Phase 4 — Prior Art",
        "5_draft": "Phase 5 — Draft",
        "6_figures": "Phase 6 — Figures",
        "7_enablement": "Phase 7 — Enablement",
        "8_redteam": "Phase 8 — Red Team",
        "9_packet": "Phase 9 — Packet",
        "10_final": "Phase 10 — Final"
    }
    icons = {"complete": "✅", "in_progress": "🔄", "not_started": "⬜", "blocked": "🔴"}
    for key, label in phase_labels.items():
        status = phases.get(key, "not_started")
        icon = icons.get(status, "?")
        print(f"   {icon} {label}: {status}")

    # Attorney flags
    flags = d.get("attorney_flags", [])
    if flags:
        print(f"\n⚠️  ATTORNEY FLAGS ({len(flags)}):")
        for f in flags:
            print(f"   • {f}")

    # Red team issues
    rt = d.get("red_team_issues", {})
    critical = rt.get("critical", [])
    important = rt.get("important", [])
    if critical or important:
        print(f"\n🔴 Red Team — Critical Issues: {len(critical)}")
        for issue in critical:
            print(f"   ❗ {issue}")
        print(f"🟡 Red Team — Important Issues: {len(important)}")
        for issue in important[:3]:
            print(f"   ⚡ {issue}")
        if len(important) > 3:
            print(f"   ... and {len(important)-3} more")

    # Deadlines
    deadlines = d.get("deadlines", {})
    if deadlines:
        print(f"\n📅 Deadlines:")
        today = date.today()
        for name, info in deadlines.items():
            dl_date = info.get("date", "?")
            desc = info.get("description", "")
            critical_flag = " 🚨" if info.get("critical") else ""
            print(f"   • {name}: {dl_date} — {desc}{critical_flag}")

    # Public disclosures
    disclosures = d.get("public_disclosures", [])
    if disclosures:
        print(f"\n📢 Public Disclosures ({len(disclosures)}):")
        for disc in disclosures:
            print(f"   • {disc.get('date','?')}: {disc.get('type','?')} — {disc.get('description','?')}")

    # Open questions
    oq = d.get("open_questions", [])
    if oq:
        print(f"\n❓ Open Questions ({len(oq)}):")
        for q in oq[:5]:
            print(f"   • {q}")
        if len(oq) > 5:
            print(f"   ... and {len(oq)-5} more")

    # Prior art references
    prior_art = d.get("prior_art", [])
    if prior_art:
        print(f"\n🔍 Prior Art ({len(prior_art)} references):")
        for pa in prior_art:
            if isinstance(pa, dict):
                pa_title = pa.get("title", "?")
                threat = pa.get("threat", "?")
                threat_icon = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}.get(threat, "⬜")
                print(f"   {threat_icon} {pa_title} (threat: {threat})")
            else:
                print(f"   • {pa}")

    # Contrarian viability
    viability = d.get("contrarian_viability")
    if viability:
        viability_icons = {"STRONG": "✅", "VIABLE_WITH_WORK": "🟡", "WEAK": "🔴", "DO_NOT_FILE": "❌"}
        icon = viability_icons.get(viability, "❓")
        print(f"\n⚔️  Contrarian Viability: {icon} {viability}")
        findings = d.get("contrarian_findings", [])
        if findings:
            for cf in findings[:5]:
                if isinstance(cf, dict):
                    dim = cf.get("dimension", "?")
                    sev = cf.get("severity", "?")
                    print(f"   • {dim}: {sev}")

    # Expansion portfolio
    expansion = d.get("expansion_ideas", [])
    if expansion:
        strong = sum(1 for e in expansion if isinstance(e, dict) and e.get("worthiness") in ("STRONG", "STRONG CANDIDATE"))
        print(f"\n💡 Expansion Portfolio: {len(expansion)} ideas, {strong} strong candidates")

    # Filing checklist summary
    checklist = d.get("filing_checklist", {})
    done = sum(1 for v in checklist.values() if v)
    total = len(checklist)
    print(f"\n📁 Filing Checklist: {done}/{total} items complete")

    print("\n" + "═" * 60)
    print("  Run 'python scripts/dossier.py export' for full markdown summary")
    print("═" * 60 + "\n")


def cmd_set(key: str, value: str):
    if not DOSSIER_FILE.exists():
        print("❌  No dossier. Run init first.")
        return
    # Bug 1 fix: remap aliases and warn on unknown keys
    key = KEY_ALIASES.get(key, key)
    if key not in EMPTY_DOSSIER:
        print(f"⚠️  Warning: {key!r} is not a known dossier field. Known fields: {sorted(EMPTY_DOSSIER.keys())}")
    d = _load()
    d[key] = value
    _save(d)
    print(f"✅  Set {key} = {value!r}")


def cmd_append(key: str, value: str):
    if not DOSSIER_FILE.exists():
        print("❌  No dossier. Run init first.")
        return
    d = _load()
    if key not in d:
        d[key] = []
    if isinstance(d[key], list):
        # Bug 2 fix: parse JSON strings into dicts/lists instead of storing raw strings
        parsed = value
        try:
            candidate = json.loads(value)
            if isinstance(candidate, (dict, list)):
                parsed = candidate
        except (json.JSONDecodeError, TypeError):
            pass
        d[key].append(parsed)
        _save(d)
        print(f"✅  Appended to {key}: {parsed!r}")
    else:
        print(f"❌  Field {key!r} is not a list — use 'set' instead.")


def cmd_phase(phase: str, status: str):
    valid_statuses = ["not_started", "in_progress", "complete", "blocked"]
    if status not in valid_statuses:
        print(f"❌  Invalid status {status!r}. Use: {valid_statuses}")
        return
    if not DOSSIER_FILE.exists():
        print("❌  No dossier. Run init first.")
        return
    d = _load()
    if phase not in d.get("phase_status", {}):
        # Try prefix match
        matches = [k for k in d["phase_status"] if k.startswith(phase)]
        # Bug 4 fix: also try suffix/substring match (e.g., "intake" -> "0_intake")
        if not matches:
            matches = [k for k in d["phase_status"] if phase in k]
        if len(matches) == 1:
            phase = matches[0]
        else:
            print(f"❌  Phase {phase!r} not found. Options: {list(d['phase_status'].keys())}")
            return
    d["phase_status"][phase] = status
    _save(d)
    print(f"✅  Phase {phase} → {status}")


def cmd_flag(msg: str):
    if not DOSSIER_FILE.exists():
        print("❌  No dossier. Run init first.")
        return
    d = _load()
    d.setdefault("attorney_flags", []).append(msg)
    _save(d)
    print(f"⚠️  Attorney flag added: {msg!r}")


def cmd_deadline(name: str, dl_date: str, desc: str, critical: bool = True):
    if not DOSSIER_FILE.exists():
        print("❌  No dossier. Run init first.")
        return
    d = _load()
    d.setdefault("deadlines", {})[name] = {
        "date": dl_date,
        "description": desc,
        "critical": critical
    }
    _save(d)
    print(f"📅  Deadline added: {name} → {dl_date} ({desc})")


def cmd_issue(severity: str, msg: str):
    valid = ["critical", "important", "optional"]
    if severity not in valid:
        print(f"❌  Severity must be one of: {valid}")
        return
    if not DOSSIER_FILE.exists():
        print("❌  No dossier. Run init first.")
        return
    d = _load()
    d.setdefault("red_team_issues", {}).setdefault(severity, []).append(msg)
    _save(d)
    icons = {"critical": "🔴", "important": "🟡", "optional": "🟢"}
    print(f"{icons[severity]}  Issue ({severity}): {msg!r}")


def cmd_validate():
    if not DOSSIER_FILE.exists():
        print("❌  No dossier. Run init first.")
        return
    d = _load()
    issues = []
    warnings = []

    # Required fields
    if not d.get("invention_title"):
        issues.append("invention_title is not set")
    if not d.get("inventors"):
        issues.append("No inventors recorded")
    else:
        for i, inv in enumerate(d["inventors"]):
            # Bug 3 fix (validate path): handle inventor stored as plain string
            if isinstance(inv, str):
                warnings.append(f"Inventor #{i} is a plain string ({inv!r}), not a structured record")
                continue
            if not inv.get("residence"):
                warnings.append(f"Inventor {inv.get('name','#'+str(i))} missing residence")
            if not inv.get("contribution"):
                warnings.append(f"Inventor {inv.get('name','#'+str(i))} missing contribution description")
    if not d.get("problem_addressed"):
        warnings.append("problem_addressed is not set")
    if not d.get("novel_concepts"):
        warnings.append("No novel concepts recorded")
    if not d.get("core_embodiments"):
        warnings.append("No core embodiments recorded")
    if not d.get("entity_status"):
        warnings.append("entity_status not set — fee calculation will be wrong")

    # Filing checklist
    checklist = d.get("filing_checklist", {})
    for item, done in checklist.items():
        if not done:
            warnings.append(f"Filing checklist item not complete: {item}")

    # Prior art phase consistency
    phase_status = d.get("phase_status", {})
    if phase_status.get("4_prior_art") == "complete" and not d.get("prior_art"):
        warnings.append("Phase 4 marked complete but no prior art references recorded")

    # Contrarian findings
    viability = d.get("contrarian_viability")
    if viability in ("WEAK", "DO_NOT_FILE"):
        issues.append(f"Contrarian viability rated {viability} — review mitigations before filing")
    contrarian_findings = d.get("contrarian_findings", [])
    for cf in contrarian_findings:
        if isinstance(cf, dict) and cf.get("severity") == "fatal":
            issues.append(f"Fatal contrarian finding: {cf.get('dimension', '?')} — {cf.get('criticism', '?')[:80]}")

    # Red team
    critical_issues = d.get("red_team_issues", {}).get("critical", [])
    if critical_issues:
        for ci in critical_issues:
            issues.append(f"Unresolved critical red-team issue: {ci}")

    # Report
    print("\n📋 DOSSIER VALIDATION REPORT")
    print("=" * 50)
    if not issues and not warnings:
        print("✅  No issues found — dossier looks solid.")
    else:
        if issues:
            print(f"\n🔴 BLOCKING ISSUES ({len(issues)}):")
            for i in issues:
                print(f"   ❗ {i}")
        if warnings:
            print(f"\n🟡 WARNINGS ({len(warnings)}):")
            for w in warnings:
                print(f"   ⚡ {w}")
    print()


def cmd_export():
    if not DOSSIER_FILE.exists():
        print("❌  No dossier. Run init first.")
        return
    d = _load()
    lines = []
    lines.append(f"# Patent Dossier — {d.get('invention_title','Untitled')}")
    lines.append(f"\n*Last updated: {d['meta'].get('last_updated','?')}*\n")

    def section(title, content):
        if content:
            lines.append(f"\n## {title}\n")
            if isinstance(content, str):
                lines.append(content)
            elif isinstance(content, list):
                for item in content:
                    if isinstance(item, dict):
                        for k, v in item.items():
                            lines.append(f"- **{k}**: {v}")
                        lines.append("")
                    else:
                        lines.append(f"- {item}")
            elif isinstance(content, dict):
                for k, v in content.items():
                    lines.append(f"- **{k}**: {v}")

    section("Problem Addressed", d.get("problem_addressed"))
    section("Novel Concepts", d.get("novel_concepts", []))
    section("Core Embodiments", d.get("core_embodiments", []))
    section("Variations", d.get("variations", []))
    section("Inventors", d.get("inventors", []))
    section("Public Disclosures", d.get("public_disclosures", []))
    section("Prior Art", d.get("prior_art", []))
    section("Attorney Flags", d.get("attorney_flags", []))
    section("Open Questions", d.get("open_questions", []))
    section("Deadlines", d.get("deadlines", {}))

    # Contrarian analysis
    viability = d.get("contrarian_viability")
    contrarian_findings = d.get("contrarian_findings", [])
    if viability or contrarian_findings:
        lines.append(f"\n## Contrarian Analysis\n")
        if viability:
            lines.append(f"**Overall Viability:** {viability}\n")
        for cf in contrarian_findings:
            if isinstance(cf, dict):
                lines.append(f"- **{cf.get('dimension', '?')}** ({cf.get('severity', '?')}): {cf.get('criticism', '?')}")
            else:
                lines.append(f"- {cf}")

    # Expansion portfolio
    section("Expansion Portfolio", d.get("expansion_ideas", []))

    rt = d.get("red_team_issues", {})
    if any(rt.values()):
        lines.append("\n## Red Team Issues\n")
        for sev, items in rt.items():
            if items:
                icon = {"critical": "🔴", "important": "🟡", "optional": "🟢"}.get(sev, "")
                lines.append(f"\n### {icon} {sev.title()}\n")
                for item in items:
                    lines.append(f"- {item}")

    # Checklist
    checklist = d.get("filing_checklist", {})
    if checklist:
        lines.append("\n## Filing Checklist\n")
        for item, done in checklist.items():
            icon = "✅" if done else "⬜"
            lines.append(f"- {icon} {item.replace('_', ' ').title()}")

    output = "\n".join(lines)
    out_path = DOSSIER_DIR / "dossier_summary.md"
    out_path.write_text(output)
    print(f"✅  Summary exported to {out_path}")
    print(output[:500] + "..." if len(output) > 500 else output)


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return

    cmd = args[0]

    if cmd == "init":
        cmd_init()
    elif cmd == "status":
        cmd_status()
    elif cmd == "set" and len(args) >= 3:
        cmd_set(args[1], " ".join(args[2:]))
    elif cmd == "append" and len(args) >= 3:
        cmd_append(args[1], " ".join(args[2:]))
    elif cmd == "phase" and len(args) >= 3:
        cmd_phase(args[1], args[2])
    elif cmd == "flag" and len(args) >= 2:
        cmd_flag(" ".join(args[1:]))
    elif cmd == "deadline" and len(args) >= 4:
        cmd_deadline(args[1], args[2], " ".join(args[3:]))
    elif cmd == "issue" and len(args) >= 3:
        cmd_issue(args[1], " ".join(args[2:]))
    elif cmd == "validate":
        cmd_validate()
    elif cmd == "export":
        cmd_export()
    else:
        print(f"Unknown command: {cmd}")
        print(__doc__)


if __name__ == "__main__":
    main()
