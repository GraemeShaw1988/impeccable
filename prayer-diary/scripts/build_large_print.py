"""Large print edition of a month's prayer diary (A4, one column, 16 pt).

Follows RNIB clear print guidance: 16 pt minimum, a plain sans serif at a
regular weight, left aligned, no italics, no capitals, no hyphenation, dark
text on white, and each day kept whole on one page.

Writes out/<DOC_NAME>_Large_Print.idml (open in Affinity) and a preview PDF,
adding pages until the month fits.

Usage:  python scripts/build_large_print.py january_2027.py out/
"""
import calendar, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_diary as B
from build_diary import E, Box, Img, Text, Page

LM, TOP, BOT = 20.0, 20.0, 272.0   # margins (mm) and bottom of the text area
W = E.PW - 2 * LM

E.PSTYLES.update({k: {**E.D, "rule": False, "keep": False, **v} for k, v in {
    "LP Title": dict(fs="Bold", size=36, lead=40, color="PFS Navy", hyph=False),
    "LP Subtitle": dict(fs="SemiBold", size=18, lead=24, color="PFS Navy", hyph=False),
    "LP Intro": dict(fs="Regular", size=16, lead=24, color="Black", hyph=False),
    "LP Day": dict(fs="Regular", size=16, lead=24, color="Black", hyph=False, sb=20,
                   rule=True, rule_off=27, rule_pad=9, keep=True),
    "LP Heading": dict(fs="Bold", size=18, lead=24, color="PFS Navy", hyph=False, sb=28, sa=4),
    "LP Body": dict(fs="Regular", size=16, lead=24, color="Black", hyph=False, sa=6),
    "LP Verse": dict(fs="Medium", size=16, lead=24, color="PFS Navy", hyph=False),
    "LP Footer": dict(fs="Regular", size=12, lead=14, color="PFS Navy", hyph=False),
    "LP Footer Right": dict(fs="Regular", size=12, lead=14, color="PFS Navy", align="right", hyph=False),
}.items()})
E.CSTYLES["LP Date"] = dict(fs="Bold", size=18, color="PFS Navy")


def story(month):
    mname = calendar.month_name[month.MONTH]
    out = []
    for day, label, text in month.DAYS:
        wd = calendar.day_name[calendar.weekday(month.YEAR, month.MONTH, day)]
        head = f"{wd} {day} {mname}" + (f", {label}" if label else "")
        out.append(("LP Day", f"[[LP Date|{head}]]\n{text}"))
    out += [
        ("LP Heading", "Pray every day"),
        ("LP Body", "Get a daily prayer reminder on your phone with PrayerMate. Visit praynow4.org/prisonfellowshipscotland"),
        ("LP Heading", "A verse for this month"),
        ("LP Verse", month.VERSE),
        ("LP Body", month.VERSE_REF),
        ("LP Heading", "Contact us"),
        ("LP Body", "Prison Fellowship Scotland\nConnect House, 42 Hollowglen Road, Glasgow G32 0DP"),
        ("LP Body", "Phone: 0141 266 0136\nEmail: office@pfscotland.org\nWebsite: pfscotland.org"),
        ("LP Body", month.CHARITY_LINE),
    ]
    return out


def pages_for(month, n):
    mname = calendar.month_name[month.MONTH]
    foot = lambda: [
        Text(LM, 278, 120, 7, [("LP Footer", f"Prayer diary, {mname} {month.YEAR} (large print)")], valign="bottom", name="Foot"),
        Text(E.PW - LM - 40, 278, 40, 7, [("LP Footer Right", "Page {PAGE}")], valign="bottom", name="Page number"),
    ]
    first = [
        Text(LM, 18, 130, 16, [("LP Title", "Prayer diary")], name="Title"),
        Text(LM, 35, 130, 9, [("LP Subtitle", f"{mname} {month.YEAR}, large print")], name="Subtitle"),
        Img(E.PW - LM - 40, 18, 40, 22, label="PFS logo\n(colour)"),
        Box(LM, 49, W, 1.5, fill="PFS Yellow", name="Rule"),
        Text(LM, 55, W, 20, [("LP Intro", month.INTRO.replace("\n", " "))], name="Intro"),
        Text(LM, 80, W, BOT - 80, story(month), thread="lp", name="Diary p1"),
    ] + foot()
    pages = [Page("A", first, "1")]
    for i in range(2, n + 1):
        pages.append(Page("A", [Text(LM, TOP, W, BOT - TOP, [], thread="lp", name=f"Diary p{i}")] + foot(), str(i)))
    return pages


def main():
    month = B.load_month(sys.argv[1]); out = sys.argv[2]
    name = month.DOC_NAME + "_Large_Print"
    for n in range(4, 20):
        res = B.render(pages_for(month, n), out, name, png="png-large")
        if not res["bad"]:
            break
    for f in os.listdir(os.path.join(out, "png-large")):   # drop images left from a longer earlier run
        if f.startswith("page-") and int(f[5:-4]) > n: os.remove(os.path.join(out, "png-large", f))
    print(f"Written {name}: {n} pages")
    print(f"Spare space on the last page: {res['slackPx'] * 25.4 / 96:.0f} mm")
    print("Overset frames:", res["bad"] or "none")


if __name__ == "__main__":
    main()
