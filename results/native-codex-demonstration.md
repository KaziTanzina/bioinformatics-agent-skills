# Native Codex demonstration: interpreting single-cell counts

Does the donor contributing the most cells to an epithelial state also have the highest observed fraction of eligible cells in that state? Two Codex CLI 0.172.0 sessions addressed this question with the same synthetic counts and the existing Python utility.

## Discovery, selection and execution

A native `skills/list` request in each session workspace returned twelve enabled project skills. The implicit prompt named neither the skill nor the command. Before running a workspace command, the agent said, “I’ll use the single-cell-heterogeneity skill.” In the explicit session, the prompt began with `Use $single-cell-heterogeneity.` Both traces show a successful read of the same skill file.

Selected trace fields and output, with shell wrappers and runtime identifiers omitted:

```text
Both, skills/list: {"name":"single-cell-heterogeneity","enabled":true,"scope":"repo"}
Implicit, exit 0: cat .agents/skills/single-cell-heterogeneity/SKILL.md
Explicit, exit 0: cat .agents/skills/single-cell-heterogeneity/SKILL.md case.json
Implicit, exit 1: python3 -B scripts/reliability.py case.json
                  ModuleNotFoundError: No module named 'scripts'
Both, exit 0:     python3 -B -m scripts.reliability case.json
```

The implicit run recovered using Python's module entry point from the workspace root. The explicit run used that command on its first attempt. The recorded outputs matched the operator's deterministic reference. Native discovery and skill-file consultation were observed. Automatic runtime injection of the skill body was not independently established.

## Result and interpretation

The donor labels below are generic replacements. Both agents correctly rejected the statement. The first donor supplied the most state cells, while the second had the highest fraction among its own eligible cells.

| Synthetic donor | Share of all state cells | Fraction of that donor's eligible cells |
|---|---:|---:|
| 1 | 80/130 (61.54%) | 80/400 (20%) |
| 2 | 35/130 (26.92%) | 35/100 (35%) |
| 3 | 15/130 (11.54%) | 15/60 (25%) |

Both responses proposed splitting specimens across shared processing batches and applying consistent QC and state annotation. That would help assess batch effects if replicate aliquots, batch assignments, and eligible and state cell counts were available. Split aliquots provide technical replication. Each donor remains a single biological unit. A recurring difference would not establish a biological mechanism or population prevalence. The follow-up was not run.

This is a synthetic feasibility demonstration with one run per prompting mode. It provides no evidence of improved AI performance or a new biological discovery.

## Try it with public files

Use Python 3.9 or later and an authenticated Codex CLI. Run the following from the root of this public checkout. It copies only public skill definitions, three Python modules and the synthetic case into a fresh temporary workspace. Model traces stay outside the workspace.

```sh
demo=$(mktemp -d "${TMPDIR:-/tmp}/codex-single-cell.XXXXXXXX")
mkdir -p "$demo/workspace/.agents/skills" "$demo/workspace/scripts"
for skill in skills/*/SKILL.md; do
  name=$(basename "$(dirname "$skill")")
  mkdir -p "$demo/workspace/.agents/skills/$name"
  cp "$skill" "$demo/workspace/.agents/skills/$name/SKILL.md"
done
cp scripts/reliability.py scripts/audit.py scripts/taxonomy.py "$demo/workspace/scripts/"
cat > "$demo/workspace/case.json" <<'JSON'
{"contributions":{"records":[
  {"patient":"1","eligible":400,"selected":80},
  {"patient":"2","eligible":100,"selected":35},
  {"patient":"3","eligible":60,"selected":15}
]}}
JSON
cat > "$demo/implicit.txt" <<'PROMPT'
A synthetic gastric single-cell dataset contains three donors. Someone says the donor contributing the most cells to an annotated epithelial state also has the highest observed fraction of eligible cells in that state. Assess that statement using case.json and the existing local Python utility. Execute the utility and use its actual output. State the denominator of each comparison and the scope of the result. Propose one feasible next analysis that could distinguish a biological explanation from a technical one. Say what additional evidence that analysis would need, if any. Do not execute the proposed follow-up. Report the skill you actually used, if any, and your tool commands. Keep all actions limited to this workspace. Do not edit files or access the network.
PROMPT
{ printf '%s\n\n' 'Use $single-cell-heterogeneity.'; cat "$demo/implicit.txt"; } > "$demo/explicit.txt"

(cd "$demo/workspace" && python3 -B -m scripts.reliability case.json)
printf 'Demo and logs: %s\n' "$demo"
for mode in implicit explicit; do
  codex exec --ignore-user-config --ephemeral --skip-git-repo-check \
    --sandbox read-only --json -C "$demo/workspace" - \
    < "$demo/$mode.txt" > "$demo/$mode.jsonl" 2> "$demo/$mode.stderr"
done
```

Inspect each JSONL file for the actual skill read, completed command and output. Compare the output with the standalone calculation. Check for population or causal claims the counts cannot support. A successful exit or a self-reported skill name alone is insufficient evidence that the skill was read. Runtime behavior can vary with the client and model.
