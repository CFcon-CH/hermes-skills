# Hermes Skills

A skills tap for [Hermes Agent](https://github.com/NousResearch/hermes-agent). It holds eleven skills that CFcon adapted for Hermes from Kherep, an Apache-2.0 agent workspace project. Each skill is a folder under `skills/` with a `SKILL.md` file and, for some skills, supporting Markdown files.

Not affiliated with or endorsed by Nous Research.

## Skills

| Skill | What it does |
| --- | --- |
| `grill` | Interviews you in rounds until a plan or decision has a testable goal, scope and acceptance criterion. |
| `prose-humanizer` | Rewrites formulaic or generated prose into specific, natural text without changing the facts. |
| `linkedin-draft` | Drafts and reviews LinkedIn posts and publishes or schedules only after explicit approval. |
| `brain-drainage` | Reviews a Central Brain or Confluence knowledge space for duplicates, weak links and evidence gaps, starting with a read-only candidate report. |
| `codebase-design` | Shared vocabulary and principles for deep modules, small interfaces and clean seams. |
| `domain-modeling` | Sharpens domain terms in `CONTEXT.md` and records architecture decisions as ADRs. |
| `improve-codebase-architecture` | Finds deepening refactors in a codebase and presents them as a self-contained HTML report. |
| `deploy-workflow` | Deploys through the project's own release contract, with authorization gates and verification at the destination. |
| `forge-bulk-op-pattern` | Queue-based pattern for high-volume operations in Atlassian Forge apps. |
| `vite-base-forge` | Makes Vite builds for Forge Custom UI use a relative base path so assets load. |
| `local-inference` | Sends privacy-tagged files only to an approved local model runner, with no cloud fallback. |

`brain-drainage` pairs with the [Central Brain plugin for Hermes](https://github.com/CFcon-CH/hermes-central-brain). That plugin publishes new observation pages but does not update existing pages, so maintenance writes need a separate service-account client that you configure yourself.

## Install

Add this repository as a tap, then search for or install a skill:

```bash
hermes skills tap add CFcon-CH/hermes-skills
hermes skills search grill
hermes skills install CFcon-CH/hermes-skills/skills/grill
```

`hermes skills tap add` reads skills from the repository's `skills/` folder. Inside a Hermes chat session the same commands are available as `/skills tap add CFcon-CH/hermes-skills` and `/skills install <identifier>`.

Hermes treats this repository as a community source. It scans every skill before installing it. A high-severity finding blocks a community skill unless you pass `--force`, and a critical finding blocks it even with `--force`. The tests in this repository check the format rules Hermes applies, not the result of that scan.

To remove the tap:

```bash
hermes skills tap remove CFcon-CH/hermes-skills
```

## Layout

```text
skills/<name>/SKILL.md     one folder per skill; the folder name is the skill name
skills.sh.json             optional category groupings shown by the Hermes skills hub
tests/test_skills.py       format and privacy checks (Python standard library only)
```

Run the checks with:

```bash
python -m unittest discover -s tests -v
```

## License

The skills are licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE). `codebase-design`, `domain-modeling` and `improve-codebase-architecture` are adapted from [mattpocock/skills](https://github.com/mattpocock/skills) under the MIT License; see [THIRD-PARTY.md](THIRD-PARTY.md).
