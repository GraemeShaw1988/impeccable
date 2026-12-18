# PFS Prayer Diary (monthly, A4)

A redesigned version of the Prison Fellowship Scotland prayer diary, made to open and edit in Affinity.

## Files

- `out/PFS_Prayer_Diary_December_2026.idml`: open this in Affinity.
- `out/PFS_Prayer_Diary_December_2026_preview.pdf`: how it should look.
- `december_2026.py`: the month's words. Copy it for January and change the prompts.
- `scripts/build_diary.py`: rebuilds the IDML and preview from a month file.

## Opening it in Affinity

1. Install Poppins (all weights, from Google Fonts) before you open the file.
2. In Affinity, go to File > Open and choose the `.idml` file. Save it straight away as `.afpub`. That file becomes your master template.
3. Check File > Document Setup: A4, 3 mm bleed, CMYK/8.
4. Replace the three placeholders (dashed boxes and the grey square):
   - the white logo in the header (File > Place, a vector PDF or SVG if you have one);
   - the small white logo in the footer;
   - the PrayerMate QR code.
5. Add the charity number in the footer, where it says `[VERIFY SC number]`.
6. Delete the "Placeholder Labels" layer.

## Doing next month in Affinity

The 31 days are one story threaded through four columns, so they flow and nothing needs resizing by hand.

- Each day is one paragraph in the **Day** style: the number (character style **Day Number**), a Tab, the weekday (character style **Weekday**), two spaces, then the prompt.
- To change a prompt, select its text and type over it. Everything below reflows.
- Change "December 2026" in the header and the running foot.
- If the text runs out of room (a red overflow marker on the last column), shorten the longest prompts. Don't shrink the type.

Or send the new month's prompts to Claude and it will rebuild the IDML with the weekdays filled in.

## Exporting for print

File > Export > PDF, preset PDF/X-1a:2003, with bleed and crop marks on and "Overprint black" ticked. Check with your printer which colour profile they want.

## Web version (Squarespace)

`scripts/build_web.py` turns the same month file into an interactive "Pray today" block:

```
python scripts/build_web.py january_2027.py out/
```

It writes `out/web/january-2027-squarespace.html`. To use it:

1. Upload the printable PDF to Squarespace (as a file link) and copy its URL into `PDF_URL` at the top of `build_web.py`, then rebuild.
2. On the prayer page, add a **Code Block**, set it to HTML, and paste the whole file in.
3. Each month, rebuild and replace the Code Block's contents.

The block uses the site's Poppins if it is set in Site Styles, or a system font otherwise. It makes no outside requests and sets no cookies.

Personal requests (people named by initial, health details) stay in print only: give a general prompt for those days in the month file's `WEB_OVERRIDES`.
