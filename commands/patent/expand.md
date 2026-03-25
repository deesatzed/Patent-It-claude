# /patent:expand -- Systematic Idea Expansion & Patent Portfolio Planning

You are running the **Patent Copilot** workflow. Read `~/.claude/skills/patent-copilot/SKILL.md` before proceeding.

## Your Job

Starting from the current invention dossier, systematically generate 5-10 adjacent patentable ideas using structured creativity frameworks. Each idea must be distinct enough from the original (and from each other) to support an independent patent application. The goal is to turn one patent into a portfolio strategy.

---

## Startup

```bash
python scripts/dossier.py status
```

Confirm Phase 1 (interview) is complete and `novel_concepts[]` is populated. Load:
- `invention_title`
- `problem_addressed`
- `novel_concepts[]`
- `core_embodiments[]`
- `variations[]`
- `prior_art[]` (if available -- helps avoid generating ideas that are already known)
- `contrarian_findings[]` (if available -- identifies defensive filing opportunities)

If novel_concepts is empty, tell the user to run `/patent:start` and `/patent:interview` first.

---

## Expansion Methods

Apply ALL FOUR methods below to the invention. Each method should generate 2-4 candidate ideas. After all methods, filter to the best 5-10.

### Method 1: TRIZ Inventive Principles

TRIZ (Theory of Inventive Problem Solving) provides 40 inventive principles. Apply the 10 most productive to the core invention:

1. **Segmentation** -- Can the invention be divided into independent parts? Can a component be made modular or separable?
2. **Taking Out** -- Can a critical component be extracted and used independently?
3. **Local Quality** -- Can different parts of the system be optimized differently? Can heterogeneity replace homogeneity?
4. **Asymmetry** -- Can introducing asymmetry improve the system?
5. **Merging** -- Can the invention be combined with a complementary technology for emergent properties?
6. **Universality** -- Can the invention perform multiple functions, eliminating the need for other components?
7. **Nested Doll** -- Can one system be placed inside another? Can one pass through another?
8. **Dynamization** -- Can rigid parts become flexible? Can the system adapt to operating conditions?
9. **Partial or Excessive Action** -- What if you do more or less than required? What if you only solve 80% of the problem?
10. **Transition to Another Dimension** -- Can 1D become 2D? Can single-layer become multi-layer? Can flat become spatial?

For each applicable principle: state the principle, describe the transformation, assess whether the result is patentably distinct from the original.

### Method 2: Analogical Transfer

Identify the **abstract functional principle** of the invention (what it fundamentally does, independent of domain).

Then apply that principle to 3-5 unrelated domains:
- What is the analogous problem in each domain?
- What is the analogous solution?
- Does transferring the solution create a viable, non-obvious invention?

Example: If the invention detects anomalies in medical data, consider:
- Cybersecurity (network intrusion detection)
- Manufacturing (quality control)
- Finance (fraud detection)
- Agriculture (crop disease detection)
- Infrastructure (structural health monitoring)

Each domain transfer that yields a viable invention with a different technical implementation becomes a portfolio candidate.

### Method 3: Domain Substitution

Take each core technical component of the invention and replace it with an equivalent from a different technology stack:

- Different communication protocol (Bluetooth -> UWB -> NFC -> Li-Fi)
- Different compute paradigm (cloud -> edge -> federated -> quantum)
- Different data modality (text -> image -> audio -> multimodal)
- Different platform (mobile -> wearable -> embedded -> browser)
- Different scale (individual -> enterprise -> industry -> global)

Each substitution that requires meaningfully different architecture or solves a meaningfully different problem is a candidate.

### Method 4: Constraint Inversion

List the 3-5 key constraints or assumptions of the current invention. For each:

1. **Remove the constraint** -- What invention emerges when this limitation is lifted?
2. **Invert the constraint** -- What if the opposite were true?
3. **Maximize the constraint** -- What if this limitation were extreme?

Examples:
- If the invention requires internet connectivity -> What works completely offline?
- If the invention processes data in batch -> What works in real-time streaming?
- If the invention targets experts -> What works for novices?
- If the invention produces output -> What if it prevents output (blocking/filtering)?

---

## Idea Entry Format

For each generated expansion idea:

```markdown
### Idea [N]: [TITLE]

**Generation method:** [TRIZ Principle N / Analogical Transfer from [domain] / Domain Substitution: [component] -> [replacement] / Constraint Inversion: [constraint]]

**One-paragraph description:** [Complete description of what this invention does, what problem it solves, and how it works. Be specific enough that a patent attorney could assess patentability.]

**Key differentiator from original:** [One sentence on what makes this independently patentable -- different problem, different mechanism, different domain, or different result]

**Relationship to original:** Extension / Parallel / Complement / Derivative / Independent
- Extension = builds on the original, would be a continuation-in-part
- Parallel = solves a similar problem differently
- Complement = works alongside the original
- Derivative = applies the original concept in a new domain
- Independent = shares only abstract principles with the original

**Patent-worthiness assessment:**
- Novelty: HIGH / MEDIUM / LOW -- [one-line rationale]
- Non-obviousness: HIGH / MEDIUM / LOW -- [one-line rationale]
- Utility: HIGH / MEDIUM / LOW -- [one-line rationale]
- Overall: STRONG CANDIDATE / WORTH EXPLORING / WEAK

**Suggested next step:** [What would be needed to develop this into a filing -- additional research, prototype, domain expert consultation, prior art search, etc.]
```

---

## Filtering

Generate 10-15 raw candidates across all four methods, then filter:

1. **Remove duplicates** -- ideas that are essentially the same invention stated differently
2. **Remove prior art conflicts** -- ideas already taught by references in `prior_art[]`
3. **Remove trivial variations** -- ideas that differ only in insignificant implementation details
4. **Rate the survivors** using the patent-worthiness assessment above

Present the top 5-10 that pass the filter.

Below the main list, include a "Rejected Ideas" section with one-line reasons for each rejected candidate (transparency).

---

## Portfolio Summary

```markdown
## Expansion Portfolio Summary

| # | Title | Method | Relationship | Worthiness | Priority |
|---|-------|--------|-------------|------------|----------|
| 1 | ...   | TRIZ-Segmentation | Extension | STRONG CANDIDATE | High |
| 2 | ...   | Analogical-Cybersecurity | Derivative | WORTH EXPLORING | Medium |
| 3 | ...   | Domain-Edge Computing | Parallel | STRONG CANDIDATE | High |
...

**Total candidates generated:** [N]
**After filtering:** [N]
**Strong candidates:** [N]
**Worth exploring:** [N]

## Portfolio Strategy

[2-3 paragraphs on:]
- Which ideas to file first and why (defensive value, market timing, prosecution efficiency)
- Which ideas form natural patent families (could share a common parent application)
- Offensive vs. defensive filing strategy
- Whether any ideas should be filed as continuations-in-part of the original
- Resource allocation: which ideas need the most development work before filing
```

---

## Dossier Updates

For each expansion idea that passes the filter:
```bash
python scripts/dossier.py append expansion_ideas '{"title":"...","method":"TRIZ-Segmentation","relationship":"Extension","worthiness":"STRONG CANDIDATE","priority":"High","description":"..."}'
```

---

## Output File

Write: `patent_dossier/15_expansion_portfolio.md`

Structure:
1. Methodology (which methods were applied)
2. Expansion Ideas (detailed entries, 5-10)
3. Rejected Ideas (with reasons)
4. Portfolio Summary Table
5. Portfolio Strategy
6. Recommended Next Steps

---

## Closing

> "Review the expansion portfolio above. For any idea rated STRONG CANDIDATE, you can start a new patent dossier with `/patent:start` in a separate directory. For the current invention, continue with `/patent:draft` or `/patent:review`."

> "For ideas rated WORTH EXPLORING, consider running `/patent:priorart` on the expanded idea before committing to a filing."

**DISCLAIMER:** This expansion analysis is an AI-assisted brainstorming tool. Patent-worthiness assessments are preliminary and not legal opinions. Consult a registered patent attorney before filing any patent application.
