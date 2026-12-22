# Newsletters page (pfscotland.org/newsletters)

`out/newsletters-squarespace.html` is one Code Block holding the whole page. It uses no scripts.

## Adding a new issue

1. Upload the PDF to Squarespace and note its `/s/...` address.
2. Make its cover: `python make_cover.py newsletter.pdf covers/summer-2027.webp 640 66`
3. In `issues.json`, move the current `latest` issue to the top of `previous` (title, cover and url only) and fill in `latest` with the new one. `contents` is page number, title, short description.
4. Remake the old issue's cover at the smaller size: `python make_cover.py old.pdf covers/autumn-winter-2026.webp`
5. Run `python build.py` and replace the code in the Code Block.

Issue names follow the date printed on each cover.

The newsletter is called PFSHope. `web-pdfs/` holds the 2026 issues cut to the page edge. They are not uploaded yet, so the page links to the print PDFs already on the site (`PFS-Hope-AW26-Ready-Print-V2.pdf` and `PF-Newsletter-Summer-2026-HiRes.pdf`). To switch, upload them and change the two `url` lines and the size in `issues.json`.

Squarespace fades headings in on scroll, so the block's CSS keeps them visible.
