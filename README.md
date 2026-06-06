# Fantasy Triathlon Research Vault

## Purpose
[Describe what this research vault is for - your dissertation topic, work project, personal learning, etc.]

## Structure

```
├── sources/          Notes about papers, books, articles
│   └── raw/         Original PDFs (not tracked in git)
├── concepts/        Individual concept explanations
├── themes/          Maps of Content - thematic overviews
├── questions/       Open research questions
├── _meta/           Research logs and context
└── _templates/      Note templates
```

## How to Use

### Starting a Research Session
1. Open this vault in Obsidian
2. Use Claude Code to conduct research: "Research [topic]"
3. Or manually add sources to `sources/raw/` and prompt: "Process the paper I added"

### Creating Notes
- Use templates from `_templates/` folder
- Enable Obsidian Templates plugin and set template folder to `_templates`
- Every note should link to at least 2 other notes

### Tracking Progress
- Session summaries go in `_meta/research-log.md`
- Research agenda maintained in `_meta/research-backlog.md`
- Git commits track knowledge changes

### Generating Reports
Ask Claude Code: "Summarize my research progress over the last 2 weeks"

## Quick Commands

```bash
# View research progress
cat _meta/research-log.md
cat _meta/research-backlog.md

# Git workflow (usually handled by Claude Code)
git status
git log --oneline
git push  # if connected to remote
```

## Quick Start Prompts for Claude Code

### First Time Setup
```
I'm using you as a research assistant for [describe project].

My main questions are:
- [Question 1]
- [Question 2]

Please read CLAUDE.md and confirm you understand the research focus.
```

### Common Research Tasks

**Research a topic:**
```
Research the fundamentals of [topic], creating concept notes, source notes, and a Map of Content.
```

**Process downloaded paper:**
```
I've added a paper to sources/raw/. Please process it - create source note and extract key concepts.
```

**Find connections:**
```
How does [concept A] relate to [concept B]? Create a synthesis note.
```

**Prepare for meeting:**
```
Summarize my research progress over the last 2 weeks for my supervisor meeting.
```

**Check vault health:**
```
Check for orphaned notes and suggest areas needing development.
```

**Full prompts guide:** See docs/quick-start-prompts.md in the obsidian-research-assistant repository

## Research Domain

**Focus Area:** [To be defined]

**Key Questions:**
- [Question 1]
- [Question 2]

**Current Status:** [Just started | Building foundations | Deep dive | Synthesis]

## Notes
[Any project-specific notes, conventions, or reminders]
