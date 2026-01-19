---
name: Translate Markdown to Chinese
description: Translates Markdown files to Chinese using a specific translation table, preserving formatting and terminology.
---

# Translate Markdown to Chinese

This skill translates English Markdown files into Chinese, strictly adhering to the project's terminology guidelines.

## Prerequisites

- **Translation Table**: Read the reference file at `translate/translation_table.md`. This file contains the authoritative translations for game terminology.

## Process

1.  **Read Input**: Use `view_file` to read the entire content of the target English Markdown file.
2.  **Read Glossary**: Use `view_file` to read `translate/translation_table.md` to load the current terminology into your context.
3.  **Translate**:
    - Translate the text content to Simplified Chinese.
    - **CRITICAL**: Preserve all Markdown formatting exactly.
      - Do NOT translate code blocks, file paths, or variable names.
      - Keep links `[text](url)` intact (you may translate the `text` part if it's descriptive, but NEVER the `url`).
      - Maintain table structure.
    - **Terminology**:
      - Use the Chinese terms from `translation_table.md` for specific game concepts (e.g., use "确反" for "Punish", "斗气迸放" for "Drive Impact").
      - If a term is not in the table, use standard gaming terminology or keep the English term if it's a proper noun commonly used in English (like character names if not specified).
4.  **Save Output**:
    - Construct the output filename by appending `_zh` to the basename (e.g., `game_glossary.md` -> `game_glossary_zh.md`) inside the same directory or a `zh/` subdirectory if requested.
    - Use `write_to_file` to save the translated content.
5.  **Verify**:
    - Briefly check the file to ensure Markdown syntax is valid.
    - Ensure critical terms were translated correctly according to the table.
