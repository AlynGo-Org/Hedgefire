---
id: TASK-35
title: Higgsfield is ready to use on this PC for remaking the intro film
status: Done
assignee: []
created_date: '2026-12-30T19:32:34Z'
updated_date: '2026-12-30T19:50:02Z'
labels:
  - tooling
  - art
dependencies: []
references:
  - https://github.com/higgsfield-ai/skills
  - https://github.com/higgsfield-ai/cli
  - >-
    https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp
documentation:
  - Hedgefire/Source/docs/intro.md
priority: high
type: chore
ordinal: 101000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The start-up film was made on the owner's house video server. The owner finds its quality too low and sees faults in it, and decided on 2026-12-30 to have the intro made with the Higgsfield service (https://higgsfield.ai) instead.

This card covers only the preparation: the service's MCP server, its command line tool and its official skills are installed and signed in, so that a session can work with the service. What the new film shows, and making it, is a separate piece of work that the owner will describe afterwards.

Higgsfield is a paid service: every generation from Claude Code takes credits from the owner's account. No paid generation belongs to this card without the owner's word.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The Higgsfield command line tool runs on this PC and shows the owner's signed-in account and its credit balance
- [x] #2 The Higgsfield MCP server is registered in Claude Code and reports that it is connected
- [x] #3 The official Higgsfield skills are installed and enabled in Claude Code
- [x] #4 The price of a video can be asked before it is made, without spending credits
- [x] #5 The owner's rule for spending credits is recorded where every later session reads it
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. Command line tool: `npm install -g @higgsfield/cli@1.2.5`. Its install script was read first: it downloads one archive from the project's own GitHub release and refuses it if its SHA-256 differs from the one in the package.
2. MCP server: `claude mcp add --transport http --scope user higgsfield https://mcp.higgsfield.ai/mcp`. A hosted server, so it starts no process on this PC. User scope, because the owner asked for it on this system and not for one project.
3. Skills: the official plugin, `claude plugin marketplace add higgsfield-ai/skills`, then `claude plugin install higgsfield@higgsfield`. The text of the skills was read first (version 0.14.0, commit 2700040).
4. The owner signs in twice in the browser, once for the tool (`higgsfield auth login`) and once for the server (`claude mcp login higgsfield`).
5. Checks that cost nothing: account and balance, list of models, price of a video, state of the server and of the plugin.
6. The owner's spending rule is recorded.

To undo: `claude plugin uninstall higgsfield@higgsfield`, `claude plugin marketplace remove higgsfield`, `claude mcp remove higgsfield --scope user`, `higgsfield auth logout`, `npm uninstall -g @higgsfield/cli`.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Found in the service's own help pages (2026-12-30): for Claude Code the service recommends the command line tool with its skills; the MCP server also accepts Claude Code. An active subscription is needed. In Claude Code both routes take credits: plans with unlimited models are free of charge only on the website and through the connector in Claude (web, desktop, Cowork) and ChatGPT.

Installed: command line tool 1.2.5, MCP server `higgsfield` in user scope, plugin `higgsfield@higgsfield` 0.14.0 in user scope with nine skills (about 2,600 tokens in every session, 390 of them the generation skill).

Owner's spending rule (2026-12-30): the owner approves one budget for each piece of work, after seeing the list of shots with the price of each and a total. Up to that total nothing is asked; going past it needs a new approval. The free house servers stay the default for every other picture and film, and Higgsfield is used only when the owner names it.

Sign-in: after `higgsfield auth login` the tool also needs a workspace (`higgsfield workspace list`, then `higgsfield workspace set <id>`); before that even prices are refused. `claude mcp login higgsfield` needs a real terminal window: started from a session without one it ends with exit code 1 and opens nothing. Claude Code presents itself with the document https://claude.ai/oauth/claude-code-client-metadata, so the server's change of 2027-01-01, when it stops accepting clients without such a document, does not touch it.

The server is slow at times: 3 of 21 plain requests took 7 to 14 s for the first byte, the others under 1.5 s, with a connection time of 0.1 s in every case. `claude mcp get` waits about 5 s for the list of tools, so it can report "tools fetch failed" although the setup is right; the next try was "Connected".

Prices asked with `higgsfield generate cost` on 2026-12-30 (nothing generated, the balance unchanged afterwards), for 15 s without references: Seedance 2.6 at 1080p 240 credits, 720p 105, 4k 420; Seedance 2.5 the same at 1080p and 720p, 480p draft 45; Kling 4.0 at 1080p 56.25; Kling 4.5 Preview at 1080p 37.5, 480p draft 15; MiniMax H3 Max at 768p 37.5. Veo 3.1 high, 8 s: 80. A 2k still (GPT Image 2.6) 1.25, a sound (Seed Audio) 0.1. The live list of models is newer than the text of the skills, which stops at Seedance 2.5.

Checked on 2026-12-30 with two short new sessions that loaded only this server: state `connected`, 249 tools, all nine skills present. The second one was allowed the balance tool only; the server returned the same figure as `higgsfield account status`. The list of jobs in the account is empty, so nothing was generated.

The spending rule stands in the owner's global skill policy (section "Domain routing") and in the memory of this project. It is a written rule; nothing technical blocks a generation.

A quoted price does not prove that an account may use the model. By https://higgsfield.ai/pricing.md (2026-12-30) the cheapest paid plan opens only Seedance 2.0 Fast and 2.0 Mini, and all models start with the plan above it (Plus). Paid plans put no visible watermark on the results. Access to the chosen model has to be settled before the film is planned around it.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Higgsfield is installed and signed in on this PC: the command line tool, the MCP server and the nine official skills, for every project. A new session loads all of it, the server and the tool give the same balance, and prices can be asked for free.

Not tried: a paid generation, because no budget is approved yet.

For the new film: the prices in the notes of this card, and the limit in docs/intro.md, that the game plays the intro at 1280x720 and about 4 Mbit/s and that higher rates broke the picture in earlier trials. Both belong in its plan.
<!-- SECTION:FINAL_SUMMARY:END -->
