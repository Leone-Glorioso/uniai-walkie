# Rebuild the public guides

Requirements: Node.js, Python with reportlab and pypdf, and a Unicode TrueType font supporting English and Greek (Arial or DejaVu Sans). No application dependencies are needed for HTML.

From this repository root:

```text
node tools/build-html.mjs
python tools/build-pdfs.py manuals.json site
```

Edit manuals.json as the single content source. Render every PDF page with Poppler and review the pages before publishing. Check contents links/bookmarks, HTML fragments, all role/language variants, phone/desktop layout, and release download URLs. Do not copy private project files into this repository.
