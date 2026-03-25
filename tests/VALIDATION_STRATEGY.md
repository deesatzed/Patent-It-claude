# Patent-It-Claude: Validation Strategy for Three New Modules

## Summary

This document defines the complete test and validation strategy for adding three new modules to Patent-It-Claude:

1. **`/patent:priorart`** -- Prior art search using web search, produces comparison matrix, stores in dossier.json
2. **`/patent:contrarian`** -- Devil's advocate analysis (101/102/103/112 attacks + commercial viability), produces scorecard
3. **`/patent:expand`** -- Idea expansion engine (TRIZ-based), generates 5-10 adjacent patentable ideas

The strategy is implemented as an executable pytest suite at `/Volumes/WS4TB/Patent-It_Claude/tests/test_validation_strategy.py` containing **130 test cases** organized into 7 sections. The current baseline is **89 passed, 41 skipped** (skipped tests gate on artifacts that the build has not yet created).

### Testing Approach

- **Framework**: pytest (Python 3.13+)
- **Coverage Target**: 100% of dossier.py subcommands, 100% of command .md structural requirements, all cross-module consistency checks
- **No mock/simulation**: All tests exercise the real `dossier.py` script via subprocess, operating on real temporary dossier files
- **Test data**: Realistic QIT2 patent (Quantum Functional Equivalence Principle) data for integration tests

---

## Evidence: Test Commands

### Run the full suite
```bash
cd /Volumes/WS4TB/Patent-It_Claude
python -m pytest tests/test_validation_strategy.py -v --tb=short
```

### Run by section
```bash
# Section 1: Dossier schema extension
python -m pytest tests/ -v -k "TestDossierInit or TestDossierStatus or TestDossierSetAndAppend or TestDossierValidate or TestDossierPhaseManagement or TestDossierBackwardCompatibility or TestDossierExport"

# Section 2: Command .md structural validation
python -m pytest tests/ -v -k "CommandMd or Priorart or Contrarian or Expand"

# Section 3: install.sh validation
python -m pytest tests/ -v -k "TestInstallScript"

# Section 4: SKILL.md consistency
python -m pytest tests/ -v -k "TestSkillMd"

# Section 5: Integration with QIT2 data
python -m pytest tests/ -v -k "TestIntegration"

# Section 6: Edge cases
python -m pytest tests/ -v -k "TestEdgeCases"

# Section 7: Cross-module consistency
python -m pytest tests/ -v -k "TestCrossModule"
```

### Show only failures and skips
```bash
python -m pytest tests/test_validation_strategy.py -v --tb=short -q 2>&1 | grep -E "FAILED|SKIPPED|ERROR|passed|failed"
```

---

## Risks: What Could Go Wrong with Each Module

### 1. `/patent:priorart` Risks

| Risk | Severity | Detection | Mitigation |
|------|----------|-----------|------------|
| Web search returns no results or irrelevant results | High | Manual inspection of output; cannot be tested deterministically | Command must include fallback guidance for manual search; test validates it mentions web search methodology |
| Comparison matrix format inconsistent with dossier `prior_art[]` schema | High | `test_priorart_field_structure_matches_spec` validates structure | Define exact JSON schema: `{title, number, date, teaches, delta}` |
| New `prior_art_search_results` field breaks existing dossier files | High | `TestDossierBackwardCompatibility` suite (3 tests) | Use `.get()` with defaults everywhere; never require new fields in `validate` for v1 dossiers |
| Command .md references nonexistent phases or commands | Medium | `test_new_command_no_nonexistent_phase_references`, `test_new_command_no_nonexistent_command_references` | Regex scan of all `/patent:X` and `dossier.py phase X` references against known registries |
| Command .md missing canonical structure | Medium | 10 parametrized structural tests per new command | Template checklist enforced by tests |

### 2. `/patent:contrarian` Risks

| Risk | Severity | Detection | Mitigation |
|------|----------|-----------|------------|
| Missing coverage of one or more USC sections (101/102/103/112) | Critical | Four dedicated tests (`test_contrarian_mentions_101` through `_112`) | Each test asserts the section number appears in the .md file |
| Scorecard schema undefined or inconsistent | High | `test_contrarian_produces_scorecard` + integration test on `contrarian_analysis` field | Define scorecard JSON schema upfront: `{section: {score: int, note: str}}` |
| `contrarian_analysis` field missing from EMPTY_DOSSIER | High | `test_init_new_fields_present_after_extension` | Field must be added to `EMPTY_DOSSIER` dict with default `None` or `{}` |
| Overly harsh critique discourages filing when patent is actually strong | Medium | Cannot be tested automatically | Command .md must include balanced framing and scoring thresholds |
| Commercial viability section missing | Medium | `test_contrarian_mentions_commercial_viability` | Test scans for commercial/market/business/viability terms |

### 3. `/patent:expand` Risks

| Risk | Severity | Detection | Mitigation |
|------|----------|-----------|------------|
| TRIZ methodology not referenced or misapplied | Medium | `test_expand_mentions_triz` | Test asserts "TRIZ" appears in the .md; command .md must cite specific TRIZ principles |
| Output not stored in dossier | High | `test_append_to_new_expansion_portfolio` tests the dossier field | Define `expansion_portfolio[]` field with schema: `{title, triz_principle, description}` |
| Generated ideas are trivial or non-patentable | High | Cannot be tested deterministically | Command .md must include patentability criteria and filtering instructions |
| Adjacent ideas overlap with existing prior art | Medium | Manual review; priorart command should be run after expand | Command .md should recommend running `/patent:priorart` on expansion results |
| `expansion_portfolio` field breaks old dossiers | High | `TestDossierBackwardCompatibility` suite | Use `.get("expansion_portfolio", [])` pattern |

### 4. `dossier.py` Schema Extension Risks

| Risk | Severity | Detection | Mitigation |
|------|----------|-----------|------------|
| Adding new fields changes EMPTY_DOSSIER but breaks `init` | Critical | `TestDossierInit` (8 tests) | Run `test_init_creates_valid_json` after every schema change |
| `status` crashes when new fields are absent (old dossier loaded) | Critical | `test_status_with_missing_new_fields` | All new field access must use `.get()` with defaults |
| `status` crashes when unexpected future fields are present | Medium | `test_status_with_extra_unknown_fields` | Status should only read known keys, ignore unknown |
| `validate` gains false positives on old dossiers | High | `TestDossierBackwardCompatibility.test_old_dossier_loads_without_error` runs validate | New validation rules should be version-gated or optional |
| Schema version not bumped | Low | `test_old_dossier_with_v1_schema_marker` baseline; manual check needed | Bump `version` to `"1.1"` and `schema` to `"patent-copilot-v1.1"` when adding fields |

### 5. `install.sh` Risks

| Risk | Severity | Detection | Mitigation |
|------|----------|-----------|------------|
| New .md files not copied because install.sh hardcodes file list | Low (currently uses glob) | `test_install_script_copies_all_md_files` verifies `*.md` glob | The existing glob `*.md` pattern will automatically pick up new files |
| install.sh summary does not list new commands | Low | `test_install_summary_lists_all_commands` (checks existing; should be extended) | Add new commands to the COMMANDS echo block |
| SKILL.md not updated with new command table entries | Medium | `test_skill_lists_existing_commands` + manual check | SKILL.md Slash Commands table must be updated |

---

## Actions: Ordered Test Execution Plan

### Phase A: Pre-Build Baseline (COMPLETE)

| Step | Command | Pass Criteria | Status |
|------|---------|---------------|--------|
| A1 | `python -m pytest tests/ -v --tb=short` | 89 passed, 41 skipped, 0 failed | PASSED |
| A2 | Verify all existing commands have canonical structure | 18 parametrized tests pass | PASSED |
| A3 | Verify dossier.py handles all 11 phases | 11 parametrized tests pass | PASSED |
| A4 | Verify backward compatibility baseline | 3 tests pass | PASSED |
| A5 | Verify install.sh copies all existing commands | 5 tests pass | PASSED |
| A6 | Verify cross-module consistency | 4 tests pass | PASSED |
| A7 | Verify QIT2 integration tests | 8 tests pass | PASSED |

### Phase B: Schema Extension (dossier.py changes)

| Step | Command | Pass Criteria |
|------|---------|---------------|
| B1 | Add `contrarian_analysis`, `expansion_portfolio`, `prior_art_search_results` to `EMPTY_DOSSIER` in `dossier.py` | Fields added with appropriate defaults (`None`, `[]`, or `{}`) |
| B2 | `python -m pytest tests/ -v -k "TestDossierInit"` | `test_init_new_fields_present_after_extension` no longer skipped, passes |
| B3 | `python -m pytest tests/ -v -k "TestDossierBackwardCompatibility"` | All 3 backward compat tests still pass |
| B4 | `python -m pytest tests/ -v -k "TestDossierStatus"` | All 5 status tests still pass (including missing-field and extra-field tests) |
| B5 | `python -m pytest tests/ -v -k "TestDossierSetAndAppend"` | `test_set_new_contrarian_field` and `test_append_to_new_expansion_portfolio` no longer skip, pass |
| B6 | If `validate` or `status` are extended to show new fields, run full suite | 0 failures |

### Phase C: Command .md Creation

| Step | Command | Pass Criteria |
|------|---------|---------------|
| C1 | Create `/Volumes/WS4TB/Patent-It_Claude/commands/patent/priorart.md` | File exists |
| C2 | Create `/Volumes/WS4TB/Patent-It_Claude/commands/patent/contrarian.md` | File exists |
| C3 | Create `/Volumes/WS4TB/Patent-It_Claude/commands/patent/expand.md` | File exists |
| C4 | `python -m pytest tests/ -v -k "TestNewCommandMdStructure"` | All 30 parametrized tests pass (10 structural checks x 3 commands) |
| C5 | `python -m pytest tests/ -v -k "TestPriorartCommandSpecifics"` | All 4 content tests pass |
| C6 | `python -m pytest tests/ -v -k "TestContrarianCommandSpecifics"` | All 6 content tests pass |
| C7 | `python -m pytest tests/ -v -k "TestExpandCommandSpecifics"` | All 4 content tests pass |
| C8 | `python -m pytest tests/ -v -k "TestCrossModuleConsistency"` | All 4 consistency tests pass |

### Phase D: install.sh and SKILL.md Updates

| Step | Command | Pass Criteria |
|------|---------|---------------|
| D1 | Add new commands to `install.sh` COMMANDS summary block | New commands listed in echo output |
| D2 | Add new commands to SKILL.md Slash Commands table | `/patent:priorart`, `/patent:contrarian`, `/patent:expand` listed |
| D3 | `python -m pytest tests/ -v -k "TestInstallScript"` | All 5 tests pass |
| D4 | `python -m pytest tests/ -v -k "TestSkillMd"` | All 4 tests pass |
| D5 | Run install.sh to temp directory, verify new commands appear | Manual verification |

### Phase E: Full Integration

| Step | Command | Pass Criteria |
|------|---------|---------------|
| E1 | `python -m pytest tests/test_validation_strategy.py -v --tb=short` | **130 passed, 0 skipped, 0 failed** |
| E2 | Manual test: Run `/patent:priorart` with QIT2 data in Claude Code | Produces comparison matrix, stores in dossier.json |
| E3 | Manual test: Run `/patent:contrarian` with QIT2 data | Produces scorecard with 101/102/103/112 analysis |
| E4 | Manual test: Run `/patent:expand` with QIT2 data | Generates 5-10 adjacent ideas with TRIZ references |
| E5 | Verify dossier.json after all three commands | All new fields populated, existing fields untouched |

---

## Test Coverage Map

| Component | Tests | Pre-Build Status | Post-Build Target |
|-----------|-------|------------------|-------------------|
| `dossier.py init` | 8 | 7 passed, 1 skipped | 8 passed |
| `dossier.py status` | 5 | 5 passed | 5 passed |
| `dossier.py set/append` | 8 | 6 passed, 2 skipped | 8 passed |
| `dossier.py validate` | 3 | 3 passed | 3 passed |
| `dossier.py phase` | 14 | 14 passed | 14 passed |
| `dossier.py backward compat` | 3 | 3 passed | 3 passed |
| `dossier.py export` | 1 | 1 passed | 1 passed |
| Existing command .md structure | 18 | 18 passed | 18 passed |
| New command .md structure | 30 | 30 skipped | 30 passed |
| priorart.md content specifics | 4 | 4 skipped | 4 passed |
| contrarian.md content specifics | 6 | 6 skipped | 6 passed |
| expand.md content specifics | 4 | 4 skipped | 4 passed |
| install.sh | 5 | 5 passed | 5 passed |
| SKILL.md consistency | 4 | 4 passed | 4 passed |
| QIT2 integration | 8 | 8 passed | 8 passed |
| Edge cases | 11 | 11 passed | 11 passed |
| Cross-module consistency | 4 | 4 passed | 4 passed |
| **TOTAL** | **130** | **89 passed, 41 skipped** | **130 passed, 0 skipped** |

---

## Schema Changes Required in dossier.py

The following fields must be added to `EMPTY_DOSSIER` in `/Volumes/WS4TB/Patent-It_Claude/scripts/dossier.py`:

```python
# Add after "support_matrix" (line ~66):
"contrarian_analysis": None,       # {section: {score, note}} scorecard from /patent:contrarian
"expansion_portfolio": [],         # [{title, triz_principle, description, patentability_note}]
"prior_art_search_results": [],    # [{query, source, date_searched, results_count, top_hits[]}]
```

These fields are accessed via `.get()` in all read paths (status, validate, export) to maintain backward compatibility with v1.0 dossiers that lack them.

---

## Command .md Template Requirements

Every new command .md file MUST contain:

1. **Line 1**: `# /patent:<name> -- <Description>`
2. **Line 3**: `You are running the **Patent Copilot** workflow. Read ~/.claude/skills/patent-copilot/SKILL.md before proceeding.`
3. **Section**: `## Your Job` -- what the command does
4. **Section**: `## Startup` -- including `python scripts/dossier.py status`
5. **Section**: Protocol/procedure specific to the command
6. **Section**: `## Output Files` -- what files are produced
7. **References**: Only reference phases and commands that exist in the schema
8. **Dossier updates**: Include the exact `dossier.py` commands to run when the command completes

---

## Gap Action Plan

If any test fails after the build:

1. **Structural failures** (missing sections in .md, missing fields in dossier): Fix immediately. These are build-step omissions.
2. **Backward compatibility failures**: Audit every access to new fields in dossier.py. Replace `d["new_field"]` with `d.get("new_field", default)`.
3. **Cross-reference failures** (nonexistent phase/command references): Edit the .md file to use only valid identifiers.
4. **install.sh failures**: Update the COMMANDS summary echo block.
5. **SKILL.md failures**: Update the Slash Commands table.

No gap is waived. All 130 tests must pass before the build is considered complete.
