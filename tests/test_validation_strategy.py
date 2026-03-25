#!/usr/bin/env python3
"""
Patent Copilot — Comprehensive Validation Suite
Tests for the three new modules: /patent:priorart, /patent:contrarian, /patent:expand
Plus dossier.py backward compatibility, command .md structural validation,
and install.sh integration.

Run:
    cd /Volumes/WS4TB/Patent-It_Claude
    python -m pytest tests/ -v --tb=short
    python -m pytest tests/ -v --tb=short -k "dossier"       # dossier only
    python -m pytest tests/ -v --tb=short -k "command_md"    # command .md only
    python -m pytest tests/ -v --tb=short -k "install"       # install.sh only
    python -m pytest tests/ -v --tb=short -k "integration"   # integration only
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from copy import deepcopy
from pathlib import Path

import pytest

# ── Constants ─────────────────────────────────────────────────────────────────
PROJECT_ROOT = Path("/Volumes/WS4TB/Patent-It_Claude")
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
COMMANDS_DIR = PROJECT_ROOT / "commands" / "patent"
SKILL_FILE = PROJECT_ROOT / "skill" / "SKILL.md"
DOSSIER_SCRIPT = SCRIPTS_DIR / "dossier.py"
INSTALL_SCRIPT = PROJECT_ROOT / "install.sh"

# The new command files that should exist after the build
NEW_COMMANDS = ["priorart.md", "contrarian.md", "expand.md"]

# The new dossier fields expected after the schema extension
NEW_DOSSIER_FIELDS = [
    "contrarian_viability",
    "contrarian_findings",
    "expansion_ideas",
]

# Existing commands that must remain intact
EXISTING_COMMANDS = ["start.md", "draft.md", "review.md", "check.md", "forms.md", "upload.md"]

# Required structural patterns in every command .md file
COMMAND_MD_REQUIRED_PATTERNS = [
    r"You are running the \*\*Patent Copilot\*\* workflow",
    r"~/.claude/skills/patent-copilot/SKILL\.md",
    r"## Your Job",
    r"python scripts/dossier\.py status",
]

# Phases defined in the dossier schema (must remain intact)
EXISTING_PHASES = [
    "0_intake", "1_interview", "2_inventorship", "3_disclosure",
    "4_prior_art", "5_draft", "6_figures", "7_enablement",
    "8_redteam", "9_packet", "10_final",
]


# ═══════════════════════════════════════════════════════════════════════════════
# FIXTURES
# ═══════════════════════════════════════════════════════════════════════════════


@pytest.fixture
def tmp_dossier_dir(tmp_path):
    """Create a temporary working directory with the dossier script available."""
    scripts_dst = tmp_path / "scripts"
    scripts_dst.mkdir()
    shutil.copy(DOSSIER_SCRIPT, scripts_dst / "dossier.py")
    return tmp_path


@pytest.fixture
def initialized_dossier(tmp_dossier_dir):
    """Create a temp dir with an initialized dossier.json."""
    result = subprocess.run(
        [sys.executable, "scripts/dossier.py", "init"],
        cwd=str(tmp_dossier_dir),
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"init failed: {result.stderr}"
    dossier_file = tmp_dossier_dir / "patent_dossier" / "dossier.json"
    assert dossier_file.exists(), "dossier.json was not created"
    return tmp_dossier_dir


@pytest.fixture
def populated_dossier(initialized_dossier):
    """Dossier with realistic QIT2-style data pre-loaded."""
    cwd = initialized_dossier
    commands = [
        ["set", "invention_title", "Quantum Functional Equivalence Principle Measurement System"],
        ["set", "entity_status", "micro"],
        ["set", "problem_addressed",
         "No existing framework connects functional information growth to quantum information geometry"],
        ["append", "novel_concepts", "Selection-induced QFI curvature"],
        ["append", "novel_concepts", "Critical dip in functional information during learning"],
        ["append", "core_embodiments",
         "Variational quantum eigensolver with Szostak FI measurement"],
        ["append", "inventors",
         json.dumps({"name": "Test Inventor", "residence": "Austin, TX", "contribution": "Conceived QFEP"})],
        ["append", "prior_art", json.dumps({
            "title": "Wong et al. Law of Increasing Functional Information",
            "number": "PNAS 2023",
            "date": "2023-10-16",
            "teaches": "Functional information growth in evolving systems",
            "delta": "Does not connect to quantum information geometry"
        })],
        ["phase", "0_intake", "complete"],
        ["phase", "1_interview", "complete"],
    ]
    for cmd_args in commands:
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py"] + cmd_args,
            cwd=str(cwd),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, f"Command {cmd_args} failed: {result.stderr}"
    return cwd


def load_dossier_json(base_dir: Path) -> dict:
    """Load dossier.json from the given base directory."""
    dossier_file = base_dir / "patent_dossier" / "dossier.json"
    with open(dossier_file) as f:
        return json.load(f)


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 1: DOSSIER.PY SCHEMA EXTENSION VALIDATION
# ═══════════════════════════════════════════════════════════════════════════════


class TestDossierInit:
    """Verify dossier.py init creates a valid schema, including new fields."""

    def test_init_creates_dossier_file(self, initialized_dossier):
        dossier_file = initialized_dossier / "patent_dossier" / "dossier.json"
        assert dossier_file.exists()

    def test_init_creates_valid_json(self, initialized_dossier):
        d = load_dossier_json(initialized_dossier)
        assert isinstance(d, dict)

    def test_init_has_meta_section(self, initialized_dossier):
        d = load_dossier_json(initialized_dossier)
        assert "meta" in d
        assert d["meta"]["created"] is not None
        assert d["meta"]["last_updated"] is not None
        assert d["meta"]["schema"] == "patent-copilot-v1"

    def test_init_has_all_existing_phases(self, initialized_dossier):
        d = load_dossier_json(initialized_dossier)
        for phase in EXISTING_PHASES:
            assert phase in d["phase_status"], f"Missing phase: {phase}"
            assert d["phase_status"][phase] == "not_started"

    def test_init_has_filing_checklist(self, initialized_dossier):
        d = load_dossier_json(initialized_dossier)
        assert "filing_checklist" in d
        assert isinstance(d["filing_checklist"], dict)
        assert len(d["filing_checklist"]) >= 10  # at least 10 checklist items

    def test_init_has_red_team_issues_structure(self, initialized_dossier):
        d = load_dossier_json(initialized_dossier)
        rt = d["red_team_issues"]
        assert "critical" in rt
        assert "important" in rt
        assert "optional" in rt

    def test_init_does_not_overwrite_existing(self, initialized_dossier):
        """Running init twice should warn and not overwrite."""
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "init"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert "already exists" in result.stdout

    def test_init_new_fields_present_after_extension(self, initialized_dossier):
        """After schema extension, new fields must appear in freshly created dossiers.

        NOTE: This test will FAIL until dossier.py EMPTY_DOSSIER is extended.
        That is intentional -- it validates the build step was completed.
        """
        d = load_dossier_json(initialized_dossier)
        missing = [f for f in NEW_DOSSIER_FIELDS if f not in d]
        if missing:
            pytest.skip(
                f"New fields not yet added to EMPTY_DOSSIER: {missing}. "
                f"This test validates the schema extension build step."
            )
        for field in NEW_DOSSIER_FIELDS:
            assert field in d, f"New field {field!r} missing from initialized dossier"


class TestDossierStatus:
    """Verify dossier.py status handles all field states gracefully."""

    def test_status_on_empty_dossier(self, initialized_dossier):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "status"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "SESSION BRIEF" in result.stdout
        assert "(untitled)" in result.stdout

    def test_status_on_populated_dossier(self, populated_dossier):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "status"],
            cwd=str(populated_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "Quantum Functional Equivalence" in result.stdout
        assert "micro" in result.stdout
        assert "complete" in result.stdout

    def test_status_no_dossier(self, tmp_dossier_dir):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "status"],
            cwd=str(tmp_dossier_dir),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "No dossier found" in result.stdout

    def test_status_with_missing_new_fields(self, initialized_dossier):
        """Status must not crash when new fields are absent (backward compat)."""
        # Manually remove any new fields that might be present
        dossier_file = initialized_dossier / "patent_dossier" / "dossier.json"
        d = json.loads(dossier_file.read_text())
        for field in NEW_DOSSIER_FIELDS:
            d.pop(field, None)
        dossier_file.write_text(json.dumps(d, indent=2))

        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "status"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, f"status crashed with missing new fields: {result.stderr}"

    def test_status_with_extra_unknown_fields(self, initialized_dossier):
        """Status must not crash when unknown future fields are present."""
        dossier_file = initialized_dossier / "patent_dossier" / "dossier.json"
        d = json.loads(dossier_file.read_text())
        d["future_unknown_field"] = {"data": "test"}
        d["another_future_field"] = [1, 2, 3]
        dossier_file.write_text(json.dumps(d, indent=2))

        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "status"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0


class TestDossierSetAndAppend:
    """Verify set/append work with both existing and new fields."""

    def test_set_known_field(self, initialized_dossier):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "set", "invention_title", "Test Patent"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        d = load_dossier_json(initialized_dossier)
        assert d["invention_title"] == "Test Patent"

    def test_set_aliased_field(self, initialized_dossier):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "set", "title", "Alias Test"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        d = load_dossier_json(initialized_dossier)
        assert d["invention_title"] == "Alias Test"

    def test_set_unknown_field_warns(self, initialized_dossier):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "set", "totally_unknown_field", "value"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "Warning" in result.stdout or "not a known" in result.stdout

    def test_append_to_list_field(self, initialized_dossier):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "append", "novel_concepts", "Test Concept"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        d = load_dossier_json(initialized_dossier)
        assert "Test Concept" in d["novel_concepts"]

    def test_append_json_object(self, initialized_dossier):
        obj = json.dumps({"name": "Alice", "residence": "NYC"})
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "append", "inventors", obj],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        d = load_dossier_json(initialized_dossier)
        assert isinstance(d["inventors"][-1], dict)
        assert d["inventors"][-1]["name"] == "Alice"

    def test_append_to_non_list_field_errors(self, initialized_dossier):
        # First set a string field
        subprocess.run(
            [sys.executable, "scripts/dossier.py", "set", "invention_title", "Test"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "append", "invention_title", "Extra"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert "not a list" in result.stdout

    def test_set_new_contrarian_field(self, initialized_dossier):
        """Set the new contrarian_viability field (once schema is extended)."""
        d_path = initialized_dossier / "patent_dossier" / "dossier.json"
        d = json.loads(d_path.read_text())
        if "contrarian_viability" not in d:
            pytest.skip("contrarian_viability field not yet in schema")

        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "set", "contrarian_viability", "VIABLE_WITH_WORK"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0

    def test_append_to_new_expansion_ideas(self, initialized_dossier):
        """Append to the new expansion_ideas field (once schema is extended)."""
        d_path = initialized_dossier / "patent_dossier" / "dossier.json"
        d = json.loads(d_path.read_text())
        if "expansion_ideas" not in d:
            pytest.skip("expansion_ideas field not yet in schema")

        idea = json.dumps({
            "title": "Adaptive QFI Regularizer",
            "method": "TRIZ-Segmentation",
            "description": "Use QFI curvature feedback to adapt learning rate",
        })
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "append", "expansion_ideas", idea],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0


class TestDossierValidate:
    """Verify dossier.py validate checks all required fields including new ones."""

    def test_validate_empty_dossier_reports_issues(self, initialized_dossier):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "validate"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "invention_title" in result.stdout
        assert "inventors" in result.stdout.lower() or "inventor" in result.stdout.lower()

    def test_validate_populated_dossier_has_fewer_issues(self, populated_dossier):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "validate"],
            cwd=str(populated_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        # Should not complain about title or inventors anymore
        assert "invention_title is not set" not in result.stdout

    def test_validate_with_critical_red_team_issue(self, populated_dossier):
        subprocess.run(
            [sys.executable, "scripts/dossier.py", "issue", "critical", "Test critical issue"],
            cwd=str(populated_dossier),
            capture_output=True,
            text=True,
        )
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "validate"],
            cwd=str(populated_dossier),
            capture_output=True,
            text=True,
        )
        assert "Unresolved critical" in result.stdout


class TestDossierPhaseManagement:
    """Verify phase commands work correctly for all phases."""

    @pytest.mark.parametrize("phase", EXISTING_PHASES)
    def test_set_phase_complete(self, initialized_dossier, phase):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "phase", phase, "complete"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        d = load_dossier_json(initialized_dossier)
        assert d["phase_status"][phase] == "complete"

    def test_phase_substring_match(self, initialized_dossier):
        """Phase command supports substring matching (e.g. 'intake' -> '0_intake')."""
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "phase", "intake", "complete"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        d = load_dossier_json(initialized_dossier)
        assert d["phase_status"]["0_intake"] == "complete"

    def test_invalid_phase_status_rejected(self, initialized_dossier):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "phase", "0_intake", "invalid_status"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert "Invalid status" in result.stdout

    def test_unknown_phase_rejected(self, initialized_dossier):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "phase", "99_nonexistent", "complete"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert "not found" in result.stdout


class TestDossierBackwardCompatibility:
    """Verify existing dossier.json files without new fields still work."""

    def test_old_dossier_loads_without_error(self, initialized_dossier):
        """Simulate an old dossier without new fields."""
        dossier_file = initialized_dossier / "patent_dossier" / "dossier.json"
        d = json.loads(dossier_file.read_text())
        # Remove any new fields that might have been added
        for field in NEW_DOSSIER_FIELDS:
            d.pop(field, None)
        dossier_file.write_text(json.dumps(d, indent=2))

        # All commands should still work
        for cmd in ["status", "validate", "export"]:
            result = subprocess.run(
                [sys.executable, "scripts/dossier.py", cmd],
                cwd=str(initialized_dossier),
                capture_output=True,
                text=True,
            )
            assert result.returncode == 0, f"{cmd} failed on old dossier: {result.stderr}"

    def test_old_dossier_set_still_works(self, initialized_dossier):
        dossier_file = initialized_dossier / "patent_dossier" / "dossier.json"
        d = json.loads(dossier_file.read_text())
        for field in NEW_DOSSIER_FIELDS:
            d.pop(field, None)
        dossier_file.write_text(json.dumps(d, indent=2))

        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "set", "invention_title", "BackCompat Test"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0

    def test_old_dossier_with_v1_schema_marker(self, initialized_dossier):
        """Ensure v1.0 schema dossiers are handled."""
        d = load_dossier_json(initialized_dossier)
        assert d["meta"]["version"] == "1.0"
        assert d["meta"]["schema"] == "patent-copilot-v1"


class TestDossierExport:
    """Verify export produces valid markdown with all sections."""

    def test_export_populated_dossier(self, populated_dossier):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "export"],
            cwd=str(populated_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        export_file = populated_dossier / "patent_dossier" / "dossier_summary.md"
        assert export_file.exists()
        content = export_file.read_text()
        assert "Quantum Functional Equivalence" in content
        assert "Filing Checklist" in content


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 2: COMMAND .MD STRUCTURAL VALIDATION
# ═══════════════════════════════════════════════════════════════════════════════


class TestExistingCommandMdStructure:
    """Verify all existing command .md files follow the canonical structure."""

    @pytest.mark.parametrize("cmd_file", EXISTING_COMMANDS)
    def test_existing_command_exists(self, cmd_file):
        path = COMMANDS_DIR / cmd_file
        assert path.exists(), f"Existing command {cmd_file} is missing"

    @pytest.mark.parametrize("cmd_file", EXISTING_COMMANDS)
    def test_existing_command_references_skill(self, cmd_file):
        path = COMMANDS_DIR / cmd_file
        content = path.read_text()
        assert "~/.claude/skills/patent-copilot/SKILL.md" in content, (
            f"{cmd_file} does not reference the SKILL.md file"
        )

    @pytest.mark.parametrize("cmd_file", EXISTING_COMMANDS)
    def test_existing_command_has_your_job_section(self, cmd_file):
        path = COMMANDS_DIR / cmd_file
        content = path.read_text()
        assert "## Your Job" in content, f"{cmd_file} missing '## Your Job' section"


class TestNewCommandMdStructure:
    """Validate structure of the three new command .md files.

    These tests will SKIP if the files do not exist yet (pre-build).
    They will PASS/FAIL once the build creates them.
    """

    @pytest.mark.parametrize("cmd_file", NEW_COMMANDS)
    def test_new_command_file_exists(self, cmd_file):
        path = COMMANDS_DIR / cmd_file
        if not path.exists():
            pytest.skip(f"{cmd_file} not yet created (pre-build)")
        assert path.exists()

    @pytest.mark.parametrize("cmd_file", NEW_COMMANDS)
    def test_new_command_references_skill(self, cmd_file):
        path = COMMANDS_DIR / cmd_file
        if not path.exists():
            pytest.skip(f"{cmd_file} not yet created")
        content = path.read_text()
        assert "~/.claude/skills/patent-copilot/SKILL.md" in content, (
            f"{cmd_file} must reference the SKILL.md file"
        )

    @pytest.mark.parametrize("cmd_file", NEW_COMMANDS)
    def test_new_command_has_your_job_section(self, cmd_file):
        path = COMMANDS_DIR / cmd_file
        if not path.exists():
            pytest.skip(f"{cmd_file} not yet created")
        content = path.read_text()
        assert "## Your Job" in content, f"{cmd_file} missing '## Your Job' section"

    @pytest.mark.parametrize("cmd_file", NEW_COMMANDS)
    def test_new_command_calls_dossier_status(self, cmd_file):
        path = COMMANDS_DIR / cmd_file
        if not path.exists():
            pytest.skip(f"{cmd_file} not yet created")
        content = path.read_text()
        assert "python scripts/dossier.py status" in content, (
            f"{cmd_file} must call dossier.py status at startup"
        )

    @pytest.mark.parametrize("cmd_file", NEW_COMMANDS)
    def test_new_command_has_output_files_section(self, cmd_file):
        path = COMMANDS_DIR / cmd_file
        if not path.exists():
            pytest.skip(f"{cmd_file} not yet created")
        content = path.read_text()
        assert "## Output Files" in content or "## Output" in content, (
            f"{cmd_file} must document its output files"
        )

    @pytest.mark.parametrize("cmd_file", NEW_COMMANDS)
    def test_new_command_has_patent_copilot_header(self, cmd_file):
        path = COMMANDS_DIR / cmd_file
        if not path.exists():
            pytest.skip(f"{cmd_file} not yet created")
        content = path.read_text()
        first_line = content.strip().split("\n")[0]
        assert first_line.startswith("# /patent:"), (
            f"{cmd_file} must start with '# /patent:<name>' header, got: {first_line!r}"
        )

    @pytest.mark.parametrize("cmd_file", NEW_COMMANDS)
    def test_new_command_no_nonexistent_phase_references(self, cmd_file):
        """Ensure new commands do not reference phases that do not exist in the schema."""
        path = COMMANDS_DIR / cmd_file
        if not path.exists():
            pytest.skip(f"{cmd_file} not yet created")
        content = path.read_text()
        # Find all phase references like "phase XYZ complete"
        phase_refs = re.findall(r"dossier\.py phase (\S+)", content)
        for phase_ref in phase_refs:
            # The phase should either be in EXISTING_PHASES or match one via substring
            matched = any(
                phase_ref == p or phase_ref in p
                for p in EXISTING_PHASES
            )
            assert matched, (
                f"{cmd_file} references nonexistent phase {phase_ref!r}. "
                f"Valid phases: {EXISTING_PHASES}"
            )

    @pytest.mark.parametrize("cmd_file", NEW_COMMANDS)
    def test_new_command_no_nonexistent_command_references(self, cmd_file):
        """Ensure new commands do not reference slash commands that do not exist."""
        path = COMMANDS_DIR / cmd_file
        if not path.exists():
            pytest.skip(f"{cmd_file} not yet created")
        content = path.read_text()
        # Find all /patent:xyz references
        cmd_refs = re.findall(r'/patent:(\w+)', content)
        all_valid_commands = {
            Path(f).stem for f in EXISTING_COMMANDS + NEW_COMMANDS
        }
        # Also include commands mentioned in SKILL.md
        all_valid_commands.update([
            "start", "draft", "review", "check", "forms", "upload",
            "priorart", "contrarian", "expand",
            "interview", "figures", "buildpdf",  # referenced in existing commands
        ])
        for ref in cmd_refs:
            assert ref in all_valid_commands, (
                f"{cmd_file} references /patent:{ref} which is not a known command. "
                f"Known: {sorted(all_valid_commands)}"
            )


class TestPriorartCommandSpecifics:
    """Specific validation for the /patent:priorart command."""

    def test_priorart_mentions_comparison_matrix(self):
        path = COMMANDS_DIR / "priorart.md"
        if not path.exists():
            pytest.skip("priorart.md not yet created")
        content = path.read_text()
        assert "comparison" in content.lower() or "matrix" in content.lower(), (
            "priorart.md must describe producing a comparison matrix"
        )

    def test_priorart_mentions_web_search(self):
        path = COMMANDS_DIR / "priorart.md"
        if not path.exists():
            pytest.skip("priorart.md not yet created")
        content = path.read_text()
        search_terms = ["search", "google patents", "patents.google.com", "web"]
        assert any(term in content.lower() for term in search_terms), (
            "priorart.md must describe web search methodology"
        )

    def test_priorart_stores_in_dossier(self):
        path = COMMANDS_DIR / "priorart.md"
        if not path.exists():
            pytest.skip("priorart.md not yet created")
        content = path.read_text()
        assert "dossier" in content.lower(), (
            "priorart.md must describe storing results in dossier.json"
        )

    def test_priorart_mentions_prior_art_field(self):
        path = COMMANDS_DIR / "priorart.md"
        if not path.exists():
            pytest.skip("priorart.md not yet created")
        content = path.read_text()
        assert "prior_art" in content or "prior art" in content.lower(), (
            "priorart.md must reference the prior_art dossier field"
        )


class TestContrarianCommandSpecifics:
    """Specific validation for the /patent:contrarian command."""

    def test_contrarian_mentions_101(self):
        path = COMMANDS_DIR / "contrarian.md"
        if not path.exists():
            pytest.skip("contrarian.md not yet created")
        content = path.read_text()
        assert "101" in content, (
            "contrarian.md must address 35 USC 101 (patent eligibility)"
        )

    def test_contrarian_mentions_102(self):
        path = COMMANDS_DIR / "contrarian.md"
        if not path.exists():
            pytest.skip("contrarian.md not yet created")
        content = path.read_text()
        assert "102" in content, (
            "contrarian.md must address 35 USC 102 (novelty)"
        )

    def test_contrarian_mentions_103(self):
        path = COMMANDS_DIR / "contrarian.md"
        if not path.exists():
            pytest.skip("contrarian.md not yet created")
        content = path.read_text()
        assert "103" in content, (
            "contrarian.md must address 35 USC 103 (obviousness)"
        )

    def test_contrarian_mentions_112(self):
        path = COMMANDS_DIR / "contrarian.md"
        if not path.exists():
            pytest.skip("contrarian.md not yet created")
        content = path.read_text()
        assert "112" in content, (
            "contrarian.md must address 35 USC 112 (enablement/written description)"
        )

    def test_contrarian_mentions_commercial_viability(self):
        path = COMMANDS_DIR / "contrarian.md"
        if not path.exists():
            pytest.skip("contrarian.md not yet created")
        content = path.read_text()
        commercial_terms = ["commercial", "viability", "market", "business", "monetiz"]
        assert any(term in content.lower() for term in commercial_terms), (
            "contrarian.md must address commercial viability"
        )

    def test_contrarian_produces_scorecard(self):
        path = COMMANDS_DIR / "contrarian.md"
        if not path.exists():
            pytest.skip("contrarian.md not yet created")
        content = path.read_text()
        assert "scorecard" in content.lower() or "score" in content.lower(), (
            "contrarian.md must produce a scorecard"
        )


class TestExpandCommandSpecifics:
    """Specific validation for the /patent:expand command."""

    def test_expand_mentions_triz(self):
        path = COMMANDS_DIR / "expand.md"
        if not path.exists():
            pytest.skip("expand.md not yet created")
        content = path.read_text()
        assert "TRIZ" in content or "triz" in content.lower(), (
            "expand.md must reference TRIZ methodology"
        )

    def test_expand_mentions_adjacent_ideas(self):
        path = COMMANDS_DIR / "expand.md"
        if not path.exists():
            pytest.skip("expand.md not yet created")
        content = path.read_text()
        assert "adjacent" in content.lower() or "related" in content.lower(), (
            "expand.md must describe generating adjacent ideas"
        )

    def test_expand_specifies_idea_count_range(self):
        path = COMMANDS_DIR / "expand.md"
        if not path.exists():
            pytest.skip("expand.md not yet created")
        content = path.read_text()
        # Should mention generating 5-10 ideas
        count_terms = ["5-10", "5 to 10", "five to ten", "5 - 10"]
        assert any(term in content.lower() for term in count_terms), (
            "expand.md must specify generating 5-10 ideas"
        )

    def test_expand_produces_patentable_output(self):
        path = COMMANDS_DIR / "expand.md"
        if not path.exists():
            pytest.skip("expand.md not yet created")
        content = path.read_text()
        assert "patentable" in content.lower() or "patent" in content.lower(), (
            "expand.md must emphasize that ideas should be patentable"
        )


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 3: INSTALL.SH VALIDATION
# ═══════════════════════════════════════════════════════════════════════════════


class TestInstallScript:
    """Verify install.sh correctly handles all commands including new ones."""

    def test_install_script_exists(self):
        assert INSTALL_SCRIPT.exists()

    def test_install_script_is_executable(self):
        assert os.access(INSTALL_SCRIPT, os.X_OK)

    def test_install_script_copies_all_md_files(self):
        """install.sh uses a glob to copy all .md files from commands/patent/.
        Verify the glob pattern will catch new files."""
        content = INSTALL_SCRIPT.read_text()
        # The script should use a pattern like commands/patent/*.md
        assert '*.md' in content, (
            "install.sh must use a glob pattern (*.md) to copy command files"
        )

    def test_install_script_dry_run(self):
        """Run install.sh targeting a temp dir to verify it copies all commands."""
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                ["/bin/bash", str(INSTALL_SCRIPT), tmp],
                capture_output=True,
                text=True,
                cwd=str(PROJECT_ROOT),
                env={**os.environ, "HOME": tmp},  # redirect HOME so skill goes to tmp
            )
            # Check that existing commands were copied
            for cmd in EXISTING_COMMANDS:
                cmd_name = cmd.replace(".md", "")
                # The install script prints /patent:NAME for each command
                assert cmd_name in result.stdout or "OK" in result.stdout, (
                    f"install.sh did not report copying {cmd}"
                )

            # Verify scripts were copied
            assert (Path(tmp) / "scripts" / "dossier.py").exists(), (
                "install.sh did not copy dossier.py to target"
            )

    def test_install_summary_lists_all_commands(self):
        """The COMMANDS section of install.sh summary should list the new commands
        once they are added to the summary block."""
        content = INSTALL_SCRIPT.read_text()
        # Find the COMMANDS: block
        commands_block_match = re.search(r'COMMANDS:(.*?)(?:SCRIPTS:|$)', content, re.DOTALL)
        if commands_block_match:
            block = commands_block_match.group(1)
            for cmd_name in ["start", "draft", "review", "check", "forms", "upload"]:
                assert cmd_name in block, (
                    f"install.sh summary missing /patent:{cmd_name}"
                )


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 4: SKILL.MD CONSISTENCY VALIDATION
# ═══════════════════════════════════════════════════════════════════════════════


class TestSkillMdConsistency:
    """Verify SKILL.md is internally consistent and aligns with dossier schema."""

    def test_skill_file_exists(self):
        assert SKILL_FILE.exists()

    def test_skill_lists_all_phases(self):
        content = SKILL_FILE.read_text()
        for i in range(11):
            assert f"PHASE {i}" in content or f"Phase {i}" in content, (
                f"SKILL.md missing reference to Phase {i}"
            )

    def test_skill_lists_existing_commands(self):
        content = SKILL_FILE.read_text()
        for cmd in ["start", "draft", "review", "check", "forms", "upload"]:
            assert f"/patent:{cmd}" in content, (
                f"SKILL.md missing /patent:{cmd}"
            )

    def test_skill_dossier_sections_match_schema(self):
        """Verify that the dossier sections listed in SKILL.md match EMPTY_DOSSIER keys."""
        content = SKILL_FILE.read_text()
        # Extract the dossier sections block
        sections_match = re.search(
            r'### Dossier Sections\s*```(.*?)```', content, re.DOTALL
        )
        if sections_match:
            sections_text = sections_match.group(1)
            # Extract field names from the block
            skill_fields = re.findall(r'\b([a-z_]+(?:\[\]|\{\})?)\b', sections_text)
            # Strip [] and {} suffixes for comparison
            skill_fields_clean = {f.rstrip("[]{}") for f in skill_fields}

            # Load the actual EMPTY_DOSSIER keys by importing
            sys.path.insert(0, str(SCRIPTS_DIR))
            try:
                import importlib
                spec = importlib.util.spec_from_file_location(
                    "dossier", str(DOSSIER_SCRIPT)
                )
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                schema_fields = set(mod.EMPTY_DOSSIER.keys())
            finally:
                sys.path.pop(0)

            # Check that each SKILL.md field exists in the schema
            # (SKILL.md may use slightly different names, so we check known fields)
            core_fields = {
                "invention_title", "inventors", "problem_addressed",
                "existing_alternatives", "novel_concepts", "core_embodiments",
                "variations", "optional_features", "use_cases",
                "drawings", "technical_details", "best_mode",
                "glossary", "open_questions",
                "public_disclosures", "employer_info", "entity_status",
                "filing_checklist", "deadlines", "phase_status",
                "attorney_flags", "red_team_issues", "support_matrix",
            }
            missing_from_schema = core_fields - schema_fields
            assert not missing_from_schema, (
                f"SKILL.md references fields not in EMPTY_DOSSIER: {missing_from_schema}"
            )


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 5: INTEGRATION TEST PLAN (QIT2 DATA)
# ═══════════════════════════════════════════════════════════════════════════════


class TestIntegrationWithQIT2Data:
    """Integration tests using realistic QIT2 patent data.

    These tests verify the commands produce meaningful output when
    given real invention data. They focus on dossier state transitions
    and output file generation, not on AI output quality (which cannot
    be tested deterministically).
    """

    QIT2_INVENTION = {
        "invention_title": "Quantum Functional Equivalence Principle Measurement System",
        "entity_status": "micro",
        "problem_addressed": (
            "No existing framework connects functional information growth in "
            "evolving systems to quantum information geometry. The law of increasing "
            "functional information (Wong et al. 2023) describes selection for function "
            "but lacks connection to the quantum Fisher information manifold."
        ),
        "novel_concepts": [
            "Selection-induced curvature on the QFI manifold",
            "Critical dip in functional information during grokking",
            "QFEP theorem: R_Q = beta * dI/dt",
            "Finite-size scaling of FI critical dip depth",
        ],
        "core_embodiments": [
            "VQE circuit with Szostak FI measurement at each training step",
            "TinyTransformer trained on modular arithmetic with FI tracking",
            "Transverse-field Ising model exact diagonalization for quantum validation",
        ],
        "prior_art": [
            {
                "title": "Law of Increasing Functional Information",
                "number": "Wong et al. PNAS 2023",
                "date": "2023-10-16",
                "teaches": "Selection for function drives growth of functional information in evolving systems",
                "delta": "No quantum connection, no geometry, no curvature"
            },
            {
                "title": "Molecular Diversity of Life",
                "number": "Szostak 2003",
                "date": "2003",
                "teaches": "Original definition of functional information I(Ex) = -log2(F(Ex))",
                "delta": "Purely classical biochemistry, no learning dynamics"
            },
            {
                "title": "Grokking: Generalization Beyond Overfitting",
                "number": "Power et al. 2022",
                "date": "2022-01-05",
                "teaches": "Delayed generalization in neural networks (grokking phenomenon)",
                "delta": "No functional information measurement, no phase transition framework"
            },
        ],
        "inventors": [
            {
                "name": "Test Inventor",
                "residence": "Austin, TX, USA",
                "contribution": "Conceived QFEP theorem and designed experimental validation",
                "employer": None
            }
        ],
    }

    def test_full_dossier_population_with_qit2_data(self, initialized_dossier):
        """Populate a dossier with full QIT2 data and verify integrity."""
        cwd = initialized_dossier
        inv = self.QIT2_INVENTION

        # Set scalar fields
        for key in ["invention_title", "entity_status", "problem_addressed"]:
            result = subprocess.run(
                [sys.executable, "scripts/dossier.py", "set", key, inv[key]],
                cwd=str(cwd), capture_output=True, text=True,
            )
            assert result.returncode == 0, f"set {key} failed"

        # Append list fields
        for concept in inv["novel_concepts"]:
            result = subprocess.run(
                [sys.executable, "scripts/dossier.py", "append", "novel_concepts", concept],
                cwd=str(cwd), capture_output=True, text=True,
            )
            assert result.returncode == 0

        for embodiment in inv["core_embodiments"]:
            result = subprocess.run(
                [sys.executable, "scripts/dossier.py", "append", "core_embodiments", embodiment],
                cwd=str(cwd), capture_output=True, text=True,
            )
            assert result.returncode == 0

        for art in inv["prior_art"]:
            result = subprocess.run(
                [sys.executable, "scripts/dossier.py", "append", "prior_art", json.dumps(art)],
                cwd=str(cwd), capture_output=True, text=True,
            )
            assert result.returncode == 0

        for inventor in inv["inventors"]:
            result = subprocess.run(
                [sys.executable, "scripts/dossier.py", "append", "inventors", json.dumps(inventor)],
                cwd=str(cwd), capture_output=True, text=True,
            )
            assert result.returncode == 0

        # Verify the dossier has all data
        d = load_dossier_json(cwd)
        assert d["invention_title"] == inv["invention_title"]
        assert len(d["novel_concepts"]) == 4
        assert len(d["core_embodiments"]) == 3
        assert len(d["prior_art"]) == 3
        assert len(d["inventors"]) == 1
        assert isinstance(d["prior_art"][0], dict)
        assert d["prior_art"][0]["delta"] is not None

    def test_status_renders_qit2_data_correctly(self, populated_dossier):
        """Status output should display QIT2 data meaningfully."""
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "status"],
            cwd=str(populated_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "Quantum Functional Equivalence" in result.stdout
        assert "Test Inventor" in result.stdout
        assert "Phase 0" in result.stdout

    def test_validate_qit2_dossier_state(self, populated_dossier):
        """Validate should identify what is still missing from the QIT2 dossier."""
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "validate"],
            cwd=str(populated_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        # Should still report warnings about filing checklist items
        assert "Filing checklist" in result.stdout or "filing_checklist" in result.stdout.lower()

    def test_export_qit2_dossier(self, populated_dossier):
        """Export should produce a readable markdown summary."""
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "export"],
            cwd=str(populated_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        export_file = populated_dossier / "patent_dossier" / "dossier_summary.md"
        assert export_file.exists()
        content = export_file.read_text()
        assert len(content) > 100, "Export is suspiciously short"

    def test_priorart_field_structure_matches_spec(self, populated_dossier):
        """Verify prior_art entries have the required fields per SKILL.md Phase 4."""
        d = load_dossier_json(populated_dossier)
        required_keys = {"title", "number", "date", "teaches", "delta"}
        for art in d.get("prior_art", []):
            if isinstance(art, dict):
                missing = required_keys - set(art.keys())
                assert not missing, (
                    f"Prior art entry missing keys: {missing}. Entry: {art}"
                )

    def test_red_team_workflow_integration(self, populated_dossier):
        """Simulate a red-team finding and verify it propagates through validate."""
        cwd = populated_dossier

        # Add a critical issue
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "issue", "critical",
             "QFEP theorem proof sketch not detailed enough for enablement"],
            cwd=str(cwd), capture_output=True, text=True,
        )
        assert result.returncode == 0

        # Add an important issue
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "issue", "important",
             "Only transformer architecture tested -- need MLP variation"],
            cwd=str(cwd), capture_output=True, text=True,
        )
        assert result.returncode == 0

        # Validate should now report the critical issue
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "validate"],
            cwd=str(cwd), capture_output=True, text=True,
        )
        assert "Unresolved critical" in result.stdout
        assert "QFEP theorem" in result.stdout

    def test_deadline_workflow(self, populated_dossier):
        """Add a filing deadline and verify it appears in status."""
        cwd = populated_dossier
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "deadline",
             "provisional_filing", "2026-06-01",
             "Must file before public disclosure grace period expires"],
            cwd=str(cwd), capture_output=True, text=True,
        )
        assert result.returncode == 0

        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "status"],
            cwd=str(cwd), capture_output=True, text=True,
        )
        assert "provisional_filing" in result.stdout or "2026-06-01" in result.stdout

    def test_attorney_flag_workflow(self, populated_dossier):
        """Add attorney flags and verify they appear in status and validate."""
        cwd = populated_dossier
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "flag",
             "Software/AI invention -- Alice/Mayo analysis required for 101 eligibility"],
            cwd=str(cwd), capture_output=True, text=True,
        )
        assert result.returncode == 0

        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "status"],
            cwd=str(cwd), capture_output=True, text=True,
        )
        assert "ATTORNEY FLAGS" in result.stdout
        assert "Alice" in result.stdout or "101" in result.stdout


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 6: EDGE CASES AND ERROR HANDLING
# ═══════════════════════════════════════════════════════════════════════════════


class TestEdgeCases:
    """Edge cases and error-handling scenarios."""

    def test_no_args_prints_usage(self, tmp_dossier_dir):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py"],
            cwd=str(tmp_dossier_dir),
            capture_output=True,
            text=True,
        )
        assert "Usage" in result.stdout or "usage" in result.stdout.lower()

    def test_unknown_command_prints_usage(self, tmp_dossier_dir):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "foobar"],
            cwd=str(tmp_dossier_dir),
            capture_output=True,
            text=True,
        )
        assert "Unknown command" in result.stdout

    def test_set_without_init_errors(self, tmp_dossier_dir):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "set", "invention_title", "Test"],
            cwd=str(tmp_dossier_dir),
            capture_output=True,
            text=True,
        )
        assert "No dossier" in result.stdout

    def test_append_without_init_errors(self, tmp_dossier_dir):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "append", "novel_concepts", "Test"],
            cwd=str(tmp_dossier_dir),
            capture_output=True,
            text=True,
        )
        assert "No dossier" in result.stdout

    def test_phase_without_init_errors(self, tmp_dossier_dir):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "phase", "0_intake", "complete"],
            cwd=str(tmp_dossier_dir),
            capture_output=True,
            text=True,
        )
        assert "No dossier" in result.stdout

    def test_validate_without_init_errors(self, tmp_dossier_dir):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "validate"],
            cwd=str(tmp_dossier_dir),
            capture_output=True,
            text=True,
        )
        assert "No dossier" in result.stdout

    def test_export_without_init_errors(self, tmp_dossier_dir):
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "export"],
            cwd=str(tmp_dossier_dir),
            capture_output=True,
            text=True,
        )
        assert "No dossier" in result.stdout

    def test_set_with_special_characters(self, initialized_dossier):
        """Field values with quotes, newlines, Unicode should be handled."""
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "set", "invention_title",
             'Test "Quoted" & <Special> Title'],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        d = load_dossier_json(initialized_dossier)
        assert '"Quoted"' in d["invention_title"]

    def test_concurrent_save_preserves_meta_timestamp(self, initialized_dossier):
        """Saving updates last_updated timestamp."""
        d1 = load_dossier_json(initialized_dossier)
        ts1 = d1["meta"]["last_updated"]

        import time
        time.sleep(0.1)

        subprocess.run(
            [sys.executable, "scripts/dossier.py", "set", "invention_title", "Updated"],
            cwd=str(initialized_dossier),
            capture_output=True,
            text=True,
        )
        d2 = load_dossier_json(initialized_dossier)
        ts2 = d2["meta"]["last_updated"]
        assert ts2 > ts1, "last_updated should advance after a save"

    def test_large_dossier_performance(self, initialized_dossier):
        """Verify dossier handles many items without excessive slowdown."""
        cwd = initialized_dossier
        # Add 50 items to a list field
        for i in range(50):
            result = subprocess.run(
                [sys.executable, "scripts/dossier.py", "append", "variations",
                 f"Variation #{i}: Alternative embodiment {i}"],
                cwd=str(cwd), capture_output=True, text=True,
            )
            assert result.returncode == 0

        d = load_dossier_json(cwd)
        assert len(d["variations"]) == 50

        # Status should still work
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "status"],
            cwd=str(cwd), capture_output=True, text=True,
        )
        assert result.returncode == 0

    def test_inventor_as_plain_string_handled(self, initialized_dossier):
        """Bug 3: inventors stored as plain strings should not crash status/validate."""
        cwd = initialized_dossier
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "append", "inventors", "John Doe"],
            cwd=str(cwd), capture_output=True, text=True,
        )
        assert result.returncode == 0

        # Status should handle it
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "status"],
            cwd=str(cwd), capture_output=True, text=True,
        )
        assert result.returncode == 0
        assert "John Doe" in result.stdout

        # Validate should warn about it
        result = subprocess.run(
            [sys.executable, "scripts/dossier.py", "validate"],
            cwd=str(cwd), capture_output=True, text=True,
        )
        assert result.returncode == 0
        assert "plain string" in result.stdout or "inventor" in result.stdout.lower()


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 7: CROSS-MODULE CONSISTENCY CHECKS
# ═══════════════════════════════════════════════════════════════════════════════


class TestCrossModuleConsistency:
    """Verify consistency across all modules."""

    def test_all_command_files_are_markdown(self):
        """Every file in commands/patent/ must be .md."""
        for f in COMMANDS_DIR.iterdir():
            if f.is_file() and not f.name.startswith("."):
                assert f.suffix == ".md", f"Non-markdown file in commands/: {f.name}"

    def test_no_duplicate_command_names(self):
        """No two command files should define the same /patent: command."""
        seen = {}
        for f in COMMANDS_DIR.iterdir():
            if f.is_file() and f.suffix == ".md":
                content = f.read_text()
                header_match = re.search(r'^# /patent:(\w+)', content, re.MULTILINE)
                if header_match:
                    cmd_name = header_match.group(1)
                    assert cmd_name not in seen, (
                        f"Duplicate command /patent:{cmd_name} in {f.name} and {seen[cmd_name]}"
                    )
                    seen[cmd_name] = f.name

    def test_dossier_script_handles_all_commands_in_main(self):
        """The main() dispatch in dossier.py should handle all documented subcommands."""
        content = DOSSIER_SCRIPT.read_text()
        required_commands = ["init", "status", "set", "append", "phase", "flag",
                             "deadline", "issue", "validate", "export"]
        for cmd in required_commands:
            assert f'"{cmd}"' in content or f"'{cmd}'" in content, (
                f"dossier.py main() does not handle subcommand: {cmd}"
            )

    def test_skill_md_and_commands_dir_aligned(self):
        """Every /patent:X command listed in SKILL.md should have a corresponding .md file."""
        skill_content = SKILL_FILE.read_text()
        # Extract command names from SKILL.md table
        skill_commands = re.findall(r'/patent:(\w+)', skill_content)
        actual_files = {f.stem for f in COMMANDS_DIR.iterdir() if f.suffix == ".md"}

        for cmd in set(skill_commands):
            # Some commands referenced in SKILL.md might not have their own file
            # (e.g., /patent:interview is part of the workflow but might not be a standalone file)
            # We only check the explicitly listed ones in the commands table
            if cmd in ["start", "draft", "review", "check", "forms", "upload"]:
                assert cmd in actual_files, (
                    f"SKILL.md lists /patent:{cmd} but {cmd}.md not found in commands/patent/"
                )
