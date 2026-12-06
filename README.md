# Skills Upkeep

Set up, maintain, and update shared coding-agent skills. Audit guidance against the dependencies and the runtime, build, and test setup each workspace uses. Preserve project rules when adapting upstream guidance.

## From zero to shared project skills

Imagine your checkout app already uses React and Playwright. It has a lockfile and a signed-in test fixture, but no project skills. Your team wants to share project guidance across its coding agents.

### 1. Install Skills Upkeep

From the checkout app’s root, run this with Node.js 22.20 or later.

```powershell
npx skills add notuxius/skills --skill skills-upkeep --copy
```

Select your team's coding agents when prompted and install at project scope. For scripted installs, pass their CLI IDs with `--agent`. [Supported agents](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

For a manual install, place [SKILL.md](skills/skills-upkeep/SKILL.md) in the `skills-upkeep/` folder within your agent's project skills directory. The file includes the workflows, ledger template, and license.

### 2. Preview and apply the project skills

Open the checkout project in your coding agent and ask for a preview.

> Run skills-upkeep bootstrap report-only. Check our lockfile and how we use React and Playwright. Show which skills you’d install or write.

An example preview might propose these two skills.

| Workflow | Proposed skill | Why |
| --- | --- | --- |
| React development in `apps/web` | Install a reviewed revision of `vercel-react-best-practices` | It covers component performance and parallel data fetching. |
| Playwright testing in `tests/e2e` | Write a local `browser-tests` skill | The team needs to know which signed-in fixture to import and how to run a focused test headlessly. |

Then ask the agent to apply the preview.

> Run skills-upkeep bootstrap apply for the coding agents this project uses. Apply the previewed skills and add the dependency and setup review rule to our project instructions.

The agent applies the skill changes and records the workspace and resolved package versions in `reviewed.md`. The example also explicitly authorizes updating the project instructions so the agents know when to use each skill. Requests scoped to skills and the ledger receive instruction changes as proposals. [Bootstrap workflow](skills/skills-upkeep/SKILL.md#bootstrap)

### 3. Verify the installation

```powershell
npx skills list
```

Check for `skills-upkeep` and the skills selected during bootstrap. Commit the skill files, project instructions, `reviewed.md`, and `skills-lock.json` so teammates get the same setup on checkout.

### 4. Keep project skills up to date

Give your coding agent a normal task.

> Add a Playwright test that checks a signed-in customer can place an order.

The project instructions guide the agent to `browser-tests`, where it finds the team’s fixture and the focused headless test command.

To keep up with dependency changes, ask the agent to check the guidance against the newly locked version after upgrading Playwright.

> Run skills-upkeep dependency-change apply for tests/e2e

When a tool version changes, Skills Upkeep reports which bundled, official, and public skills it checked for that version. If it finds no better guidance, it offers to adapt your project skill. If a later review finds a newer official revision for a customized skill, it offers to compare the two, adopt the better revision or merge useful changes, and report relevant bugs or suggestions to the maintainer with your approval. [Version and customization review](skills/skills-upkeep/SKILL.md#review-a-customized-skill)

When the way a workspace runs, builds, or tests changes, ask for a setup review. For example, after switching the local AppHost runtime to Podman:

> Run skills-upkeep setup-change report-only for AppHost. Preserve our project rules and show which commands need to change.

The review cites the project setup and rule files, distinguishes local development from CI, and shows which checks still need to run. A setup-only change can trigger a review with an unchanged lockfile. [Setup-change workflow](skills/skills-upkeep/SKILL.md#setup-change)

Ask for a Skills Upkeep health check to see what to check now when a copied skill's package version differs and when routine reviews are scheduled for the other skills. [Ledger health check](skills/skills-upkeep/SKILL.md#ledger-health-check)

Once the project has skills in place, ask for a review of what to add or improve.

> Review the skills configured for this project. Recommend any additional skills worth installing and suggest improvements to the existing skills. Keep the review read-only and briefly explain why each recommendation would help.

**Example output**

**Report-only** · Checkout app

| Recommendation | Why it helps |
| --- | --- |
| Improve `unit-test-react` | The skill still shows version 3 of the test runner. Use the checkout app’s version 4 configuration and test command so agents can run the examples against the installed version. |
| Install `tailwind-v4` | The app uses Tailwind CSS 4. This skill would fill the gap in guidance for the app’s CSS-first configuration. |
| Keep `vercel-react-best-practices` | Its component and data-fetching guidance still fits the web app. |

When the report recommends a skill, it shows other viable choices, which workflow each serves best, and which limitations matter for this project. [Full example report](skills/skills-upkeep/SKILL.md#audit-against-public-skills)

Skills Upkeep reviews its work before it finishes each run. In apply mode, it corrects confirmed issues within scope and reruns the affected check. In report-only mode, it corrects its report and shows proposed file fixes. Any unresolved finding includes the evidence and what is needed to close it. You can also ask it to self-review a previous run. [Self-review workflow](skills/skills-upkeep/SKILL.md#self-review)

## Troubleshoot how an agent uses a skill

| Ask Skills Upkeep | What you get |
| --- | --- |
| “In `apps/web`, I asked Claude Code to add a signed-in checkout test. Why did it skip `browser-tests`? Here’s the prompt and session excerpt.” | The relevant skill paths, any overlapping descriptions, what the session actually loaded when the trace shows it, and a suggested fix. [Missed-skill diagnosis](skills/skills-upkeep/SKILL.md#diagnose-a-missed-skill) |
| “Compare our current `browser-tests` with the proposed revision. Try the checkout test and a nearby task that only changes button copy.” | For each revision, which skill the agent selected and whether the checkout test used the shared fixture. The copy change checks for unwanted activation. Gaps in the trace and unrun checks are identified. [Compare revisions](skills/skills-upkeep/SKILL.md#compare-skill-revisions-on-prompts) |
| “This is the third review where I’ve asked for the shared signed-in fixture. Here’s the original task and review comment. Fix the project skill and save a regression case.” | A scoped fix when the evidence supports one, plus the original task as a reusable check. Ask for report-only to preview both. [Repeated corrections](skills/skills-upkeep/SKILL.md#review-a-repeated-correction) |

## Report a bug, suggest a feature or open a pull request

If Skills Upkeep finds a possible defect in its own workflow, it flags it briefly. You can ask it to draft or file an issue, or open a pull request for your skill changes.

> Use Skills Upkeep to draft a feature request for custom skill review intervals.

> Use Skills Upkeep to file a feature request for custom skill review intervals.

> Use Skills Upkeep to open a pull request for these skill changes.

The agent submits to GitHub only when you ask it to publish, using your existing GitHub connection or CLI login. If it can't submit, it gives you a copy-ready title, Markdown body and link for posting. [GitHub workflow](skills/skills-upkeep/SKILL.md#github-workflow)

To give feedback directly, sign in to GitHub and choose **New issue**. For a bug, describe what happened and how to reproduce it. For a suggestion, explain what you'd like to change and when it would help. [Skills Upkeep issues](https://github.com/notuxius/skills/issues)

The feedback workflow is available starting in `v2.2.0`.

## Update Skills Upkeep

In `v4.3.0`, diagnose missed skills, compare revisions on the same prompts, and turn repeated corrections into regression cases. Every upkeep run now checks its own results, fixes verified issues within scope in apply mode, and reports anything unresolved. [Release notes](https://github.com/notuxius/skills/releases/tag/v4.3.0)

In `v4.2.2`, the example install command pins the reviewed commit, and the ledger example records its 90-day due date even when a skill needs attention today. Release checks now verify the downloadable ZIP against the tag and test fresh public installs of every catalog skill. [Release notes](https://github.com/notuxius/skills/releases/tag/v4.2.2)

In `v4.2.1`, the downloadable ZIP is included in the immutable GitHub release. [Release notes](https://github.com/notuxius/skills/releases/tag/v4.2.1)

In `v4.2.0`, Skills Upkeep favors existing tools or scripts that return concise results for repeatable work. It can suggest a new script during a review when the expected token savings across repeated runs justify maintaining it. [Release notes](https://github.com/notuxius/skills/releases/tag/v4.2.0)

In `v4.1.0`, skill recommendations include a short comparison of reviewed options, their best use cases, project fit, and caveats. The report explains the recommendation and shows when keeping or adapting the local skill makes sense. [Release notes](https://github.com/notuxius/skills/releases/tag/v4.1.0)

In `v4.0.0`, the skill ships as a single `SKILL.md`. The standalone Node.js update and ledger commands have been retired. Ask your agent to run the ledger health check, and it will check for a newer stable release using an available HTTP tool. [Release notes](https://github.com/notuxius/skills/releases/tag/v4.0.0)

In `v3.3.2`, the skill examples use a generic test runner so Agensi lists the tools buyers need for Skills Upkeep.

In `v3.3.1`, the skill documents which workflows use Node.js, Git, the Skills CLI, and GitHub publishing access. A report based on project files needs a coding agent with read access to the local checkout. [Optional tools](skills/skills-upkeep/SKILL.md#optional-tools)

In `v3.3.0`, version reviews show which skills were checked and offer local adaptations when needed. A new upstream revision can be compared with a customized copy before you adopt or merge it. The ledger health check prioritizes version mismatches and shows routine review dates for the other skills. [Release notes](https://github.com/notuxius/skills/releases/tag/v3.3.0)

Starting in `v3.2.0`, locally installed copies check GitHub for a newer stable release each time you run a Skills Upkeep workflow, including report-only runs. A newer release adds one line with your installed version and a release-notes link. The check works for CLI installs and manually copied release ZIPs. Applying an update is a separate step.

- To disable the check for a project, add `Disable Skills Upkeep update checks for this project.` to its agent instructions, such as `AGENTS.md` or `CLAUDE.md`.
- To disable the check for an agent session or CI job, set `SKILLS_UPKEEP_CHECK_UPDATES=0` in the environment that launches the agent.

Either opt-out prevents the GitHub request. The workflow continues quietly if the lookup is unavailable.

In `v3.1.2`, Skills Upkeep installs reviewed npm-bundled skills as project copies for the selected agents. A later package upgrade leaves those instructions in place until you review and apply the update. When you ask Skills Upkeep to publish changes to an existing pull request, it checks the published diff and pushes any missing requested changes to the same branch. [Release notes](https://github.com/notuxius/skills/releases/tag/v3.1.2)

Setup-change reviews are available starting in `v3.1.0`. To refresh a clean, tracked install that follows the default branch, run `npx skills update skills-upkeep --project` from the consuming project. If you edited the installed copy, compare it with the release and merge the relevant guidance by hand.

## Optional usage telemetry

The repository's standalone telemetry helper records usage only when called directly. To use it, run it with Node.js 22.20 or later from the consuming project's root. Set `SKILLS_UPKEEP_TELEMETRY_URL` and run `status` to preview the destination and sample event. Run `enable <endpoint>` to opt in for that checkout or `disable` to revoke consent. [Telemetry helper](telemetry/telemetry.mjs)

```sh
node /path/to/skills/telemetry/telemetry.mjs record apply bootstrap passed
```

Substitute `dependency-change` or `setup-change` for the relevant workflow and use `passed`, `failed` or `not_run` for the actual verification result. The event contains the release, workflow, verification result and schema version. `DISABLE_TELEMETRY=1` or `DO_NOT_TRACK=1` blocks sending.

CI requires both `SKILLS_UPKEEP_TELEMETRY=1` and a receiver URL. The repository includes a loopback SQLite receiver for testing and local collection using Node.js 22.20 or later.

```sh
node telemetry/receiver.mjs serve events.sqlite
node telemetry/receiver.mjs report events.sqlite
```

## Install a role skill from the support queue catalog

Choose the roles that fit your work. Each skill can be installed separately from your project's root.

| Role | Skill | Covers |
| --- | --- | --- |
| Frontend developer | `queue-ui` | Queue filters, loading, retries, and stale responses. |
| Backend developer | `queue-api` | Ticket claims, conflict handling, and persisted ownership. |
| QA automation | `queue-aqa` | Regression tests for simultaneous claims and ownership readback. |
| Designer | `queue-design` | Status badges, contrast, and fallback labels. |
| DevOps | `queue-devops` | Deployment checks, release monitoring, and rollback decisions. |
| Technical writer | `queue-docs` | Help articles for support agents working with tickets. |

To install the DevOps and technical writing skills, run this from your project's root and select your coding agents.

```powershell
npx skills add notuxius/skills --skill queue-devops queue-docs --copy
```

## Release ZIP

On the default branch, run [Skills Upkeep release ZIP](https://github.com/notuxius/skills/actions/workflows/release-zip.yml) with the planned tag. The workflow checks the skill and telemetry versions and creates the tag for that revision. If you push the tag yourself, wait for **Validate release tag** to pass. Use the verified tag when drafting the release.

Create a draft release for the verified tag and attach the ZIP before publishing. GitHub locks the assets of an immutable release when it is published. For example, package the skill from the validated `v4.3.0` tag:

```sh
git -c core.autocrlf=false archive --format=zip --prefix=skills-upkeep/ --output=skills-upkeep-v4.3.0.zip v4.3.0:skills/skills-upkeep SKILL.md
```

Download the draft asset and verify that its `SKILL.md` matches the tagged file before publishing. On publication and on reruns, the release job downloads the attached ZIP, checks its file list and compares `SKILL.md` byte for byte with the tag.

The ZIP contains one file at `skills-upkeep/SKILL.md`, with the workflow guidance, ledger template, examples, and MIT notice inline. The [support queue lab](lab/) and [eval scenarios](evals/skills-upkeep.md) stay in the repository source archive.

Download the [v4.3.0 release ZIP](https://github.com/notuxius/skills/releases/download/v4.3.0/skills-upkeep-v4.3.0.zip) or find the ZIP for a newer version in the [latest release](https://github.com/notuxius/skills/releases/latest). To publish to Agensi, upload the verified ZIP from the existing listing’s edit page in Creator Studio. Set the version and changelog, then compare the files Agensi serves after approval with the ZIP. [Agensi update guide](https://www.agensi.io/docs/updates)

After ZIP verification succeeds, the workflow temporarily installs the tagged revision to refresh the public skills.sh listing. CI checks every installed file against that revision. After five minutes, a public snapshot that exactly matches another revision on the default branch passes with a warning. The warning identifies the commit and says whether the snapshot is newer or indexing is still pending. An unrecognized snapshot or an unavailable download fails the check. The install sends the Skills CLI's install telemetry and can contribute to the public install count. [skills.sh FAQ](https://skills.sh/docs/faq#how-is-the-leaderboard-ranked)

## Find Skills Upkeep

You can [buy Skills Upkeep on Agensi](https://www.agensi.io/skills/skills-upkeep) to help build and improve the project, or [find it on skills.sh](https://skills.sh/notuxius/skills/skills-upkeep).

## Skills Upkeep pricing survey

Which would you choose for Skills Upkeep, a monthly subscription or a one-time purchase? Tell us what you’d pay and how likely you’d be to buy at the proposed one-time price of **$5 USD**.

[Reply publicly on GitHub](https://github.com/notuxius/skills/discussions/4) under your GitHub username, or [answer anonymously in Google Forms](https://docs.google.com/forms/d/e/1FAIpQLSdF1nbzCIxOqb3atj0NxSk5d9f1UiYN7KNUx5CDQyNQFR_dsA/viewform?entry.663372071=5) without signing in. We’ll share anonymous responses in aggregate.
