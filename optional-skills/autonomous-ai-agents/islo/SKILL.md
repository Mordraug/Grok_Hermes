---
name: islo
description: "Delegate work to islo.dev — a secure sandbox CLI for AI-generated code. Each sandbox is a hardware-virtualized Kata Container running Cursor or Claude on a chosen GitHub repo. Use for autonomous build, code review, refinement, parallel planning, issue triage, and log analysis."
version: 1.0.0
author: Hermes Agent + islo-labs
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [Coding-Agent, Sandbox, Kata-Containers, Cloud, PR-Automation, Code-Review, Cross-Repo, Cursor, Claude, Delegation, Security-Isolation]
    homepage: https://islo.dev
    related_skills: [claude-code, codex, opencode, github-pr-workflow]
prerequisites:
  cli: [islo, gh]
---

# islo.dev — Hermes Orchestration Guide

[islo.dev](https://islo.dev) is a secure sandbox CLI for AI-generated code. Each `islo use` lease provisions a Kata Container VM (separate kernel, hardware isolation), clones a chosen GitHub repo into it, optionally starts a `claude` or `cursor` agent against a `--task`, and streams output back. The agent inside the sandbox can read, write, run shells, and open PRs — but it cannot exfiltrate credentials or escape the VM.

**Mental model.** Hermes's `delegate_task` spawns *in-process* children that share the parent's container. `islo use` spawns *isolated VMs* with their own kernel and an agent inside. Reach for islo when the work is heavy enough to deserve its own machine, parallel enough to deserve fan-out, cross-repo enough that one Hermes session shouldn't try, or **untrusted enough** that hardware isolation matters (running model-generated code, evaluating third-party agents, executing diffs from external contributors).

**Platforms.** macOS, Linux, and WSL2 only. The CLI talks to the islo.dev API; the actual Kata Container runs on islo's infrastructure, so any laptop the CLI installs on can drive it.

## Prerequisites

- **Install:** `curl -fsSL https://islo.dev/install.sh | sh` (sets `ISLO_VERSION` / `ISLO_DIR` env vars to override version or location)
- **Auth:** `islo login` — opens browser for Descope OAuth; prints a manual URL if no browser. Tokens go to OS keychain (macOS Keychain, Linux Secret Service); falls back to `~/.islo/auth.json`.
- **Verify:** `islo status` (auth + config + sandbox state) and `islo doctor` (system health check)
- **Project config:** `islo init` writes an `islo.yaml` in cwd with sandbox name, image, sources, tools (rust/cargo/node/etc., detected interactively)
- **gh CLI:** required for parsing GitHub URLs and polling for PRs (`gh auth status`)
- **Self-documenting CLI:** `islo schema` prints structured JSON for AI agents; `islo schema <command>` returns the full args/flags/examples for one command. **Hermes should `islo schema <cmd>` before composing any `islo` invocation it isn't certain about** — the CLI is the source of truth, not this skill.

## CLI Surface (verified — `islo schema`)

| Command | Purpose |
|---------|---------|
| `islo login [--tool github\|anthropic\|claude\|gitlab\|slack]` | Authenticate or connect an integration |
| `islo logout [--tool ...]` | Clear credentials or disconnect an integration |
| `islo init` | Setup wizard — create `islo.yaml`, detect tools |
| `islo add [TOOL]` | Add setup scripts (interactive detection if no tool given) |
| `islo use NAME [flags] [-- COMMAND]` | Lease/use a sandbox; shell, exec, or run an agent (the workhorse) |
| `islo ls` | List sandboxes (note: `ls`, not `list`) |
| `islo status [NAME]` | Show auth/config status, or detailed sandbox state |
| `islo pause NAME` | Snapshot state, free resources (resume later) |
| `islo resume NAME` | Resume a paused sandbox |
| `islo stop NAME` | Stop a running sandbox without removing it |
| `islo rm NAME -f` | Remove a sandbox (no recycle bin) |
| `islo logs SANDBOX [SESSION_ID] [--type agent\|exec\|interactive] [--follow] [--tail N] [--since 1h]` | Investigate logs by mode |
| `islo doctor` | System health check |
| `islo port-forward NAME PORT` | Forward a local port into the sandbox |
| `islo share / shares / unshare` | Manage shareable URLs for sandbox ports |
| `islo ssh NAME` | SSH into the sandbox (setup or proxy) |
| `islo snapshot ...` | Manage VM snapshots |
| `islo switch` | Switch to a different org |
| `islo api-key ...` | Manage API keys for programmatic access |
| `islo gateway ...` | Manage gateway profiles (network policy, credential injection) |
| `islo schema [COMMAND]` | Machine-readable command schema (use this from Hermes!) |
| `islo update` | Update the CLI |

**Global flags:** `--output {table,json,plain}` (env: `ISLO_OUTPUT_FORMAT`), `--no-color`. **Always pass `--output json` from Hermes** when consuming output programmatically.

## The `islo use` workhorse

`islo use` does five jobs depending on flags. Hermes should compose the right form for the task at hand.

```bash
# 1. Open an interactive shell (last resort for Hermes — prefer exec form)
islo use my-sandbox

# 2. Exec a one-shot command (preferred for Hermes — exit code is parseable)
islo use my-sandbox -- echo 'Hello from sandbox'
islo use my-sandbox -- bash -c 'npm install && npm test'

# 3. Provision a sandbox with one or more repos cloned in
islo use build-issue-42 \
  --source github://incredibuild/ibguard:main \
  --workdir ibguard

# 4. Multi-repo fan-out (multiple --source repeats)
islo use cross-repo-task \
  --source github://incredibuild/api \
  --source github://incredibuild/frontend

# 5. Start an agent against a task (the delegation form)
islo use refactor-auth \
  --source github://incredibuild/ibguard \
  --workdir ibguard \
  --agent claude \
  --task "refactor the auth module to use the new token schema; open a PR"
```

**`islo use` flags (verified):** `--agent {claude,cursor}` · `--source github://...[:branch]` (repeatable) · `--task "..."` (requires `--agent`) · `--workdir` (relative to `/workspace` or absolute) · `--image` · `--env`/`-e KEY=VALUE` (repeatable) · `--gateway-profile` · `--snapshot NAME` · `--new-session` · `--session`/`-s NAME` · `--list-sessions` · `--run-as-user`.

**Trailing args after `--`** are the command to run inside the sandbox (omit for interactive shell). Combine with `--source` to provision and run in one call.

## Cleanup safety (read first)

- **Never use wildcards** with `islo rm`. There is no recycle bin.
- **Never remove sandboxes you didn't create.** Always `islo ls --output json` first and confirm the name matches a sandbox spawned in the current Hermes session before deleting.
- After every fan-out, only `rm` the exact `$SANDBOX` names this session created. Other Hermes sessions or other users may have parallel sandboxes you'd be destroying.
- For long-lived dev sandboxes use `islo pause` / `islo resume` (state preserved, resources freed). For ephemeral fan-out work use `islo rm -f` after the PR is confirmed.

## Patterns

### Pattern 1 — Build a feature or fix a bug (autonomous PR)

When the user says *"implement issue #42"*, *"fix this bug in repo X"*, or *"add a /health endpoint to these three repos"*:

```bash
ORG=incredibuild; REPO=ibguard; ISSUE_NUM=42
TS=$(date +%s)
SANDBOX="build-${REPO}-${ISSUE_NUM}-cursor-${TS}"

# Pre-flight: existing PRs / branches for this issue
gh pr list -R $ORG/$REPO --search "linked:$ORG/$REPO#$ISSUE_NUM" --json number,title,state,url
gh api "repos/$ORG/$REPO/branches" --jq '.[].name' | grep -i "$ISSUE_NUM" || true

# Launch
islo use "$SANDBOX" \
  --source "github://${ORG}/${REPO}" \
  --workdir "$REPO" \
  --agent cursor \
  --task "$BUILD_PROMPT" \
  --output json
```

The `BUILD_PROMPT` should instruct the sandbox agent to: read the issue (`gh issue view`), explore the codebase (deps, conventions, test patterns), plan briefly, branch from default, implement in the repo's existing style, run tests (`go test`/`npm test`/`pytest`/`cargo test`), commit with explicit file paths (never `git add -A`), open a PR with `Closes #N`.

**Dual mode** (long PRs, contested designs): launch two sandboxes per task in parallel — one `--agent cursor`, one `--agent claude`. First PR wins; the second adds its perspective as a review comment. Trigger when: PR > 500 lines, > 15 files, > 10 commits, or user requests it.

**Multi-repo builds:** one sandbox per repo via `&` and `wait`, each PR cross-referencing the others. Or one sandbox with multiple `--source` flags if the agent should reason across repos in a single VM.

**Polling for completion** (no reliable agent-finished signal — use the PR as the signal):

```bash
TIMEOUT=$(($(date +%s) + 1800))
while [ $(date +%s) -lt $TIMEOUT ]; do
  PR=$(gh pr list -R $ORG/$REPO --head "$BRANCH_NAME" --json url -q '.[0].url' 2>/dev/null)
  [ -n "$PR" ] && { echo "PR: $PR"; break; }
  sleep 30
done
```

After the PR is confirmed: `islo rm "$SANDBOX" -f`.

### Pattern 2 — Review a PR

Pasted PR URL → spin a sandbox per PR with the review process injected as `--task`. Sandbox agent: gathers PR context (`gh pr view`/`gh pr diff`/prior reviews/sibling repos), cleans up prior islo.dev review artifacts (scorecard + inline comments + dismissed reviews matched by markers), reviews from multiple engineer perspectives (backend, frontend if .tsx/.jsx/.vue/CSS, security, devops, product, cross-repo), runs tests if possible, posts inline-first review (max 10 comments, severity-prefixed, prioritized critical > warning > suggestion > question > nitpick > praise), then a single scorecard comment, then a formal review action mapped from score: `≥4.0 APPROVE` / `3.5–3.9 COMMENT` / `<3.5 REQUEST_CHANGES`. Draft PRs always COMMENT only. Large PRs (>2000 lines or >30 files): focus on highest-risk files, skip nitpick/praise, note "Partial review — focused on highest-risk files" in scorecard.

### Pattern 3 — Refine (address PR review comments)

```bash
SANDBOX="refine-${REPO}-${PR_NUM}-cursor-${TS}"
islo use "$SANDBOX" \
  --source "github://${ORG}/${REPO}" --workdir "$REPO" \
  --agent cursor \
  --task "Read PR #${PR_NUM} on ${ORG}/${REPO}. Fetch all unresolved review comments via 'gh api repos/$ORG/$REPO/pulls/$PR_NUM/comments'. Address each in a focused commit. Push to the same branch. Reply on each thread with a one-line summary. Do not merge. Do not resolve threads — leave that for the reviewer."
```

### Pattern 4 — Parallel Planner (runs locally, not in a sandbox)

Planning is read-only — use Hermes `delegate_task` workers, not `islo use`. Spawn 5 parallel children:

| Worker | Goal | Sources |
|--------|------|---------|
| Requirements Analyst | What needs to be built | Issue body, Linear, Slack threads |
| Architecture Analyst | Where/how changes go | Codebase, dep graph, existing patterns |
| Risk & Dependencies | What could go wrong | Cross-repo search, CI configs, security surface |
| Prior Art | What's been tried before | PRs, issues, git history, abandoned branches |
| Operations | Deploy, monitor, runbook | CI/CD, Dockerfiles, monitoring, infra-as-code |

Merge into `./plans/${PLAN_ID}.md`: executive summary, requirements (P0/P1/P2/out-of-scope), architecture (current/target/files-to-modify), implementation phases (T-shirt sized), risk register, decision points, prior art, operations checklist, Linear-ready task table.

Depth: `quick` (~30s) / `deep` (~2min, default) / `exhaustive` (~5min, includes cross-repo cloning). Total time = slowest worker (parallel).

End by suggesting concrete next steps — Pattern 1 (Build) for the first phase, creating Linear issues from the breakdown, or resolving the Open Questions table.

### Pattern 5 — Triage Linear issues (read-only)

Pull issues via the Linear MCP server (`hermes mcp add linear-server` if not present) → enrich from Slack via the Slack MCP if Slack URLs are in the body → cross-reference codebase via up to 3 parallel `delegate_task` workers (one per repo group) using `git log --grep="ISL-NNN"`, `gh pr list --search "ISL-NNN"`, and reading source files. Classify: FIXED / STALE / ACTIVE / NEEDS_INFO / BLOCKED / IN_PROGRESS, with confidence HIGH/MEDIUM/LOW, and a suggested action (Close / Prioritize / Assign / Investigate / Design / Defer). Output a triage report grouped by recommended action with concrete code evidence (file paths, line numbers, commit hashes). **No writes to Linear, GitHub, Slack, or filesystem.**

### Pattern 6 — Log analysis (local first)

Logs are best read locally — fetch via `terminal()` (gcloud, `gh run view`, `kubectl logs`, Logfire MCP) and summarize: error patterns, time clusters, affected users/services, suspected root cause, recommended next step. If the root cause points to a code fix, hand off to Pattern 1 (Build). If it points to a Linear issue, hand off to Pattern 5 (Triage). For an *agent* sandbox's logs, use `islo logs SANDBOX --type agent --follow`; for exec stream, `--type exec`. Don't conflate the read and the write.

### Pattern 7 — Skill autoresearch

Search the local install (`ls ~/.hermes/skills`, `ls $HERMES_INSTALL/optional-skills`), the [Skills Hub](https://agentskills.io) (Hermes is compatible with the agentskills.io standard), and the Hermes repo (`gh search code "..." -R NousResearch/hermes-agent --filename SKILL.md`). Report which skills exist (with paths/links), the gap, and a recommendation: install existing, port from another agent platform, or write new. If write, propose a `feat(skills): add X` PR and offer to scaffold the SKILL.md against this skill's frontmatter conventions.

## Sandbox best practices

- **Unique sandbox names** with a timestamp suffix (`${prefix}-${repo}-${id}-${agent}-${ts}`) so parallel work doesn't collide.
- **`islo init` once per project** to drop an `islo.yaml` — the setup wizard interferes with `--task` if no `islo.yaml` exists.
- **`-- COMMAND` for one-shots**, interactive shell only when truly interactive (debugging). Hermes can parse `--output json` exit codes from exec form; PTY shells are noise to parse.
- **`--env` over `--gateway-profile` for casual env vars**; reserve `--gateway-profile` for repeatable network/credential policy.
- **`--snapshot NAME`** to restore from a known-good VM state (faster cold start, shared base image across runs).
- **`islo pause` between bursts of work**, not `islo stop` — pause snapshots and frees resources, resume is fast.
- **`islo logs --type exec --since 1h --output json`** for post-hoc debugging without polluting the orchestrator's context.
- **Sandbox test environments** lack production parity — integration tests needing real DBs, external APIs, or org-private credentials will skip; the sandbox agent should call this out in the PR description.
- **Merge conflicts** between parallel build sandboxes targeting the same repo — leave for the human reviewer; don't auto-resolve from the orchestrator.

## Reporting

After every fan-out, Hermes reports back:

- Sandbox name(s) and dashboard link(s): `https://app.islo.dev/sandboxes/$SANDBOX`
- What each sandbox is working on
- PR URL(s) once available — or sandbox names + the `islo logs SANDBOX --type agent --tail 50` hint if the timeout fires

For long fan-outs from the messaging gateway, schedule a notification on PR creation and let the user keep their TUI free.

## Integration credentials

`islo login --tool {github,gitlab,slack,claude,anthropic}` connects an integration via OAuth — credentials are injected into sandboxes whose gateway-profile permits them. Never echo these tokens in Hermes output. The sandbox agent uses `gh` (auto-authed via the integration) for GitHub work; mirror this for GitLab/Slack/etc.

## Known limitations

1. **No reliable completion API** — poll for the PR on the expected branch; `islo status` is for liveness, not done-ness; `islo logs --type agent --follow` for liveness signal.
2. **`--agent claude` doesn't pin Opus vs Sonnet** — controlled by Anthropic integration settings, not the CLI flag.
3. **Sandbox lacks production parity** — flag skipped integration tests in PRs.
4. **No `islo.yaml` in cwd** races the setup wizard with `--task` startup. Fix: `islo init` first.
5. **Wildcard `islo rm`** has no safety net. Always `islo ls --output json` first; remove only names this session created.
6. **Cross-org `gh` search** sees only what the auth token can access — private repos in other orgs won't appear.
7. **Large plans spanning 5+ repos** lose fidelity in one mega-plan; run separate plans per repo and merge phase dependencies manually.
8. **Native Windows is unsupported** — use WSL2.

## Related

- `claude-code` skill — delegate to Claude Code CLI on the local machine (no cloud sandbox)
- `codex` skill — same, for OpenAI Codex
- `github-pr-workflow` skill — PR mechanics that don't need a sandbox
- Hermes `delegate_task` tool — in-process subagent fan-out (read-only investigation, planning)

islo.dev's value over local-CLI delegation is *parallel cloud execution in hardware-isolated VMs with PRs as the return value*. Use local-CLI delegation when work is small, trusted, or read-only; use islo when the work is heavy, parallel, cross-repo, or needs Kata-Container isolation (running model-generated code, evaluating untrusted contributors, executing third-party diffs).

## Self-documentation hook

When in doubt about an `islo` flag, **don't guess** — call `islo schema <command>` from a `terminal()` and parse the JSON. The CLI ships its own schema for AI agents; this skill describes patterns, not flag minutiae.
