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

## Large print version

`scripts/build_large_print.py` makes an A4 large print edition from the same month file, following RNIB clear print guidance: Poppins Regular 16 pt, one column, no italics, no capitals, each day kept whole on a page.

```
python scripts/build_large_print.py january_2027.py out/
```

It writes `out/PFS_Prayer_Diary_<Month>_<Year>_Large_Print.idml` and a preview PDF, adding pages until nothing is overset. Open and export it in Affinity the same way as the standard diary.

## Web page (pfscotland.org/monthly-prayer-diary)

`scripts/build_web.py` turns the same month file into the Code Block for the monthly prayer diary page:

```
python scripts/build_web.py december_2026.py january_2027.py out/
```

Give it the current month and the next one. The block holds both and shows whichever month contains the visitor's date, using the clock on their own device. That means you can paste next month's block in any time during the current month, and the page switches over by itself at midnight on the 1st. Squarespace can't schedule a page change, so this is how the page updates while nobody is in the office. A `#day-7` link opens day 7 of whichever month is showing.

It writes `out/web/<month>-<year>-squarespace.html`. The block shows today's prayer, previous and next day, the whole month, download buttons for both PDFs, the month's verse and the previous prayer diaries.

Each month:

1. Export both PDFs from Affinity and name them exactly as in the month file's `PDF_URL` and `LARGE_PRINT_URL`, for example `Prayer-Diary-February-2027.pdf` and `Prayer-Diary-February-2027-Large-Print.pdf`.
2. Upload both to Squarespace as file links. Squarespace serves them from `pfscotland.org/s/<file name>`.
3. Rebuild the block with this month and next month, then replace the Code Block's contents on the page. Do this any time before the 1st.

### Previous prayer diaries

`archive.json` lists past months and their PDF links. Each build adds the month it builds, so next month's page lists this month automatically. Old PDFs stay uploaded in Squarespace; never delete a month that is listed. To correct a link, edit `archive.json` and rebuild.

### Privacy

Personal requests (people named by initial, health details) stay in print only. Give a general prompt for those days in the month file's `WEB_OVERRIDES`.

The block uses the site's Poppins if it is set in Site Styles, or a system font otherwise. It makes no outside requests and sets no cookies.

## Email to supporters (Mailchimp)

`scripts/build_email.py` builds the monthly email from the same month file:

```
python scripts/build_email.py january_2027.py out/
```

It writes `out/email/<month>-<year>-email.html`. Set the month's `EMAIL_SUBJECT`, `EMAIL_PREVIEW`, `EMAIL_OPENING` and `EMAIL_HIGHLIGHTS` in the month file first. The highlighted days turn yellow in the "Pick a day" calendar, and every date links to that day on the web page. Keep personal requests out of the highlights, because emails get forwarded.

In Mailchimp, create a campaign with a "Code your own" template and paste the file in. The greeting uses `*|FNAME|*` with "Dear friend" as the fallback. Send a test to Gmail and Outlook before the real send. The date links only work once that month's block is live on the web page, so send the email on or after the 1st.
