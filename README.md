# YouTube Facts AI

Starter project for preparing short-form videos for two YouTube channels about surprising facts.

## Current stage

This first version creates script drafts from fact entries you provide. It does **not** publish videos or upload anything to YouTube automatically. Review every fact and source before using it.

## Project structure

- `main.py`: creates a voice-over script and a simple scene plan.
- `facts.json`: example fact entries to edit.
- `output/`: generated drafts (created automatically).

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run `python main.py`.
4. Open the generated files in the `output/` folder.

## Two-channel setup

The starter uses two editable channel profiles in `main.py`. Change their names, tone, and target video length before generating drafts.

## Important

- Verify each fact with reliable sources before publishing.
- Do not put passwords, API keys, or YouTube tokens in this repository.
- Keep API keys in local environment variables if integrations are added later.
- Ask a parent/guardian to help with account setup and any paid services or publishing permissions.
