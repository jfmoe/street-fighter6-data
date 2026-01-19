---
name: Convert HTML to Markdown
description: Converts HTML files to Markdown using the project's universal converter script.
---

# Convert HTML to Markdown

This skill converts one or more HTML files to Markdown format using the `universal_html_to_md.py` script located in the project root.

## Usage

1. **Identify Input**: Determine if the user wants to convert a specific file or all files in a directory.
2. **Locate Script**: The conversion script is located at `./universal_html_to_md.py` (relative to project root).
3. **Virtual Environment**: Ensure you use the project's virtual environment python executable at `./venv/bin/python`.
4. **Run Conversion**:
   - To convert a specific file:

     ```bash
     ./venv/bin/python ./universal_html_to_md.py {absolute_path_to_html_file} --output ./markdown
     ```

   - To convert all files (default output is `markdown/` relative to script):

     ```bash
     ./venv/bin/python ./universal_html_to_md.py
     ```

5. **Verify Output**:
   - Check the output directory (`./markdown` by default) for the generated `.md` files.
   - Use `view_file` to inspect the generated Markdown.
   - **Quality Check**:
     - Ensure headings are properly formatted (e.g., `# Title`, `## Section`).
     - Check for broken tables or raw HTML artifacts.
     - Verify that images use the correct Markdown syntax `![alt](url)`.
     - If specific issues are found (e.g., repeating explanation text, broken layouts), note them for potential manual cleanup or script adjustment.
6. **Report**: Inform the user of the successful conversion and the location of the output files.
