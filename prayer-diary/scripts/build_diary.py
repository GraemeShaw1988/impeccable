"""PFS monthly Prayer Diary builder (A4, two pages, double-sided).

Reads a month file (see december_2026.py) and writes:
  out/<DOC_NAME>.idml          open in Affinity (File > Open), then save as .afpub
  out/<DOC_NAME>_preview.html  the same layout in a browser
  out/<DOC_NAME>_preview.pdf   + out/png/page-N.png (rendered with Playwright)
and prints any text frame whose copy does not fit.

It reuses the IDML writer, swatches and conventions of the PFS Hope newsletter
builder (pfs_mockup.py, alongside this file), switched to A4 with 3 mm bleed.

Usage:  python scripts/build_diary.py december_2026.py out/
"""
import calendar, html, json, os, subprocess, sys, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pfs_mockup as E
from pfs_mockup import Box, Img, Text, Page

# ------------------------------------------------------------ page geometry
E.PW, E.PH, E.BLEED = 210.0, 297.0, 3.0
M = 12.0                     # margins, all sides
GUT = 6.0                    # column gutter
COLW = (E.PW - 2 * M - GUT) / 2   # 90 mm
X1, X2 = M, M + COLW + GUT        # 12, 108
HANG = 9.0                   # day-number gutter (mm)

# ------------------------------------------------------------ styles
PT = E.PT
D = E.D
P = {
    "Diary Kicker": dict(fs="SemiBold", size=12, lead=14, color="PFS Yellow", caps=False, track=0, hyph=False),
    "Diary Title": dict(fs="Bold", size=42, lead=42, color="Paper", track=-15, hyph=False),
    "Diary Intro": dict(fs="Light Italic", size=11.5, lead=15, color="PFS Navy", hyph=False),
    # one paragraph per day: number<TAB>WEEKDAY  prompt, hanging indent
    "Day": dict(fs="Light", size=9, lead=12, color="Black", hyph=False, sb=7.5, sa=0,
                li=HANG * PT, fi=-HANG * PT, rule=True, keep=True),
    "Feature Quote": dict(fs="SemiBold Italic", size=12, lead=16, color="PFS Navy", hyph=False),
    "Quote Mark": dict(fs="Medium", size=60, lead=60, color="PFS Yellow", hyph=False),
    "Attribution": dict(fs="Medium", size=8.5, lead=11, color="PFS Navy", sb=4, hyph=False),
    "Panel Label": dict(fs="SemiBold", size=9, lead=11, color="PFS Yellow", caps=False, track=0, sa=2.5, hyph=False),
    "Panel Heading": dict(fs="Bold", size=15, lead=17, color="Paper", sa=3, hyph=False),
    "Panel Body": dict(fs="Regular", size=8.5, lead=11.5, color="Paper", sa=3, hyph=False),
    "Panel Link": dict(fs="SemiBold", size=8.5, lead=11.5, color="PFS Yellow", hyph=False),
    "Footer": dict(fs="Regular", size=8.5, lead=12, color="Paper", hyph=False),
    "Footer Small": dict(fs="Light", size=7, lead=9, color="Paper", hyph=False, sb=3),
    "Running Foot": dict(fs="Regular", size=7.5, lead=9, color="Caption Grey", hyph=False),
    "Running Foot Right": dict(fs="Regular", size=7.5, lead=9, color="Caption Grey", align="right", hyph=False),
    "Placeholder Label": dict(fs="Medium", size=7, lead=9, color="Caption Grey", align="center", hyph=False),
}
E.PSTYLES = {k: {**D, "rule": False, "keep": False, **v} for k, v in P.items()}
E.CSTYLES = {
    "Day Number": dict(fs="Bold", size=15, color="PFS Navy"),
    "Weekday": dict(fs="SemiBold", size=9, color="PFS Navy"),
    "Light": dict(fs="Light"),
    "Yellow": dict(color="PFS Yellow"),
}
E.MASTERS.clear()
E.MASTERS["A"] = dict(name="Diary", left=[], right=[])


class DiaryIDML(E.IDML):
    @staticmethod
    def style_attrs(s, full):
        a, p = E.IDML.style_attrs(s, full)
        if full and s.get("rule"):
            a += (f' RuleAbove="true" RuleAboveColor="Color/PFS Pale Blue" RuleAboveLineWeight="0.75"'
                  f' RuleAboveOffset="{s.get("rule_off", 14)}" RuleAboveWidth="ColumnWidth" RuleAboveType="StrokeStyle/$ID/Solid"')
        if full and s.get("keep"):
            a += ' KeepLinesTogether="true" KeepAllLinesTogether="true"'
        if full and s.get("li"):
            p += ('<TabList type="list"><ListItem type="record"><Alignment type="enumeration">LeftAlign</Alignment>'
                  '<AlignmentCharacter type="string">.</AlignmentCharacter><Leader type="string"></Leader>'
                  f'<Position type="unit">{s["li"]:.3f}</Position></ListItem></TabList>')
        return a, p

    def styles(self):
        return super().styles()

    def margin(self):
        return (f'<MarginPreference ColumnCount="2" ColumnGutter="{GUT * PT:.3f}" Top="{M * PT:.3f}" Bottom="{M * PT:.3f}" '
                f'Left="{M * PT:.3f}" Right="{M * PT:.3f}" ColumnDirection="Horizontal" '
                f'ColumnsPositions="0 {COLW * PT:.3f} {(COLW + GUT) * PT:.3f} {(2 * COLW + GUT) * PT:.3f}"/>')


# ------------------------------------------------------------ layout
def day_paras(month):
    out = []
    for day, label, text in month.DAYS:
        wd = calendar.day_name[calendar.weekday(month.YEAR, month.MONTH, day)]
        lab = wd + (f" · {label}" if label else "")
        out.append(("Day", f"[[Day Number|{day}]]\t[[Weekday|{lab}]]  {text}"))
    return out


def build_pages(month):
    mname = calendar.month_name[month.MONTH]
    navy, yellow = "PFS Navy", "PFS Yellow"
    B = E.BLEED
    days = day_paras(month)

    # page 1 ------------------------------------------------------
    p1 = [
        Box(-B, -B, E.PW + 2 * B, 38 + B, fill=navy, name="Header band"),
        Box(-B, 38, E.PW + 2 * B, 2.5, fill=yellow, name="Header rule"),
        Text(M, 10, 120, 7, [("Diary Kicker", f"{mname} {month.YEAR}")], name="Month"),
        Text(M, 17.5, 130, 17, [("Diary Title", "Prayer [[Light|Diary]]")], name="Title"),
        Img(150, 10, 48, 20, label="PFS logo\n(white, vector)", fill="None", stroke="Paper", sw=0.5),
        Text(M, 46, 186, 13, [("Diary Intro", month.INTRO)], name="Intro"),
        Text(X1, 62, COLW, 222, days, thread="days", name="Days col 1"),
        Text(X2, 62, COLW, 222, [], thread="days", name="Days col 2"),
        Text(M, 288, 100, 5, [("Running Foot", f"Prayer Diary  ·  {mname} {month.YEAR}")], valign="bottom", name="Foot"),
        Text(E.PW - M - 100, 288, 100, 5, [("Running Foot Right", "Continued overleaf")], valign="bottom", name="Foot"),
    ]
    # page 2 ------------------------------------------------------
    qy, fy = 220, 274
    p2 = [
        Text(X1, M, COLW, qy - M - 8, [], thread="days", name="Days col 3"),
        Text(X2, M, COLW, qy - M - 8, [], thread="days", name="Days col 4"),
        # verse
        Text(X1 - 1, qy - 3, 16, 26, [("Quote Mark", "“")], name="Quote mark"),
        Text(X1 + 13, qy + 3, COLW - 15, 40, [("Feature Quote", month.VERSE), ("Attribution", month.VERSE_REF)], name="Verse"),
        # PrayerMate panel
        Box(X2, qy, COLW, 46, fill=navy, r=4, name="PrayerMate panel"),
        Text(X2 + 6, qy + 6, 51, 36, [("Panel Label", "Pray every day"), ("Panel Heading", "We’re on PrayerMate"),
                                       ("Panel Body", "Get a daily reminder on your phone. Scan the code or visit"),
                                       ("Panel Link", month.PRAYERMATE_URL)], name="PrayerMate text"),
        Box(X2 + COLW - 30, qy + 11, 24, 24, fill="Paper", r=1.5, name="QR backing"),
        Img(X2 + COLW - 28.5, qy + 12.5, 21, 21, label="QR code\n(PrayerMate)", fill="Placeholder Grey"),
        # footer
        Box(-B, fy, E.PW + 2 * B, E.PH - fy + B, fill=navy, name="Footer band"),
        Box(-B, fy, E.PW + 2 * B, 1.5, fill=yellow, name="Footer rule"),
        Text(M, fy + 6.5, 140, 18, [("Footer", "Connect House, 42 Hollowglen Road, Glasgow G32 0DP"),
                                  ("Footer", "0141 266 0136  [[Yellow|•]]  office@pfscotland.org  [[Yellow|•]]  pfscotland.org"),
                                  ("Footer Small", month.CHARITY_LINE)], name="Contact"),
        Img(E.PW - M - 40, fy + 6.5, 40, 14, label="PFS logo\n(white)", fill="None", stroke="Paper", sw=0.5),
    ]
    return [Page("A", p1, "Front"), Page("A", p2, "Back")]


# ------------------------------------------------------------ preview
def preview_html(pages, fonts_dir):
    css = [f"@page{{size:{E.PW}mm {E.PH}mm;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}body{{background:#888}}",
           f".pg{{position:relative;width:{E.PW}mm;height:{E.PH}mm;overflow:hidden;background:#fff;page-break-after:always}}",
           ".it{position:absolute}.tf{overflow:hidden}.tf p{orphans:1;widows:1}.lab{display:flex;align-items:center;justify-content:center;white-space:pre-line}",
           ".hang{display:inline-block;vertical-align:baseline}"]
    for w in (300, 400, 500, 600, 700):
        for s in ("normal", "italic"):
            css.append(f"@font-face{{font-family:Poppins;font-weight:{w};font-style:{s};src:url('{fonts_dir}/poppins-latin-{w}-{s}.woff2')}}")
    for n, s in E.PSTYLES.items():
        c = (f".p-{E.cls_(n)}{{{E.css_font(s)}font-size:{s['size']}pt;line-height:{s['lead']}pt;color:{E.HEX[s['color']]};"
             f"text-align:{s['align']};margin-top:{s['sb']}pt;margin-bottom:{s['sa']}pt;letter-spacing:{s['track'] / 1000}em;"
             f"{'text-transform:uppercase;' if s['caps'] else ''}padding-left:{s['li']}pt;text-indent:{s['fi']}pt;")
        if s["rule"]:
            c += f"border-top:0.75pt solid #DCE3EF;padding-top:{s.get('rule_pad', 4.5)}pt;break-inside:avoid;"
        css.append(c + "}")
        if s["rule"]:
            css.append(f".tf > .p-{E.cls_(n)}:first-child{{margin-top:0}}")
    for n, s in E.CSTYLES.items():
        css.append(f".c-{E.cls_(n)}{{{E.css_font({**D, **s}) if 'fs' in s else ''}"
                   f"{'font-size:%spt;' % s['size'] if 'size' in s else ''}{'color:%s;' % E.HEX[s['color']] if 'color' in s else ''}}}")
    css.append(".c-Day_Number{line-height:0}")
    css.append(f".hang{{width:{HANG}mm;text-indent:0}}")

    def para(ps, text, page=1):
        text = text.replace('{PAGE}', str(page))
        pre, _, rest = text.partition("\t") if "\t" in text else ("", "", text)
        def r(t):
            return "".join(f"<span class='c-{E.cls_(cs)}'>{html.escape(x)}</span>" if cs else html.escape(x) for cs, x in E.runs(t)).replace("\n", "<br>")
        hang = f"<span class='hang'>{r(pre)}</span>" if pre else ""
        return f"<p class='p-{E.cls_(ps)}'>{hang}{r(rest)}</p>"

    out = [f"<!doctype html><html lang='en-GB'><head><meta charset='utf-8'><style>{''.join(css)}</style></head><body>"]
    for n, pg in enumerate(pages, 1):
        out.append(f"<div class='pg' data-page='{n}'>")
        for it in pg.items:
            st = f"left:{it.x}mm;top:{it.y}mm;width:{it.w}mm;height:{it.h}mm;"
            if isinstance(it, Text):
                va = {"top": "", "center": "display:flex;flex-direction:column;justify-content:center;",
                      "bottom": "display:flex;flex-direction:column;justify-content:flex-end;"}[it.valign]
                inner = "".join(para(ps, t, n) for ps, t in it.paras)
                if it.valign != "top": inner = f"<div>{inner}</div>"
                thr = f" data-thread='{it.thread}'" if it.thread else ""
                out.append(f"<div class='it tf'{thr} data-name='{html.escape(it.name or '')}' style='{st}padding:{it.inset}mm;{va}'>{inner}</div>")
            else:
                bd = f"border:{it.sw}pt {'dashed' if isinstance(it, Img) else 'solid'} {E.HEX[it.stroke]};" if it.stroke else ""
                rad = f"border-radius:{it.r}mm;" if it.r else ""
                lab = ""
                if isinstance(it, Img) and it.label:
                    col = "#fff" if it.fill == "None" else "#6D6E71"
                    lab = (f"<div class='lab' style='width:100%;height:100%;{E.css_font(E.PSTYLES['Placeholder Label'])}"
                           f"font-size:7pt;line-height:9pt;color:{col};text-align:center'>{html.escape(it.label)}</div>")
                out.append(f"<div class='it' style='{st}background:{E.HEX.get(it.fill, 'transparent')};{bd}{rad}'>{lab}</div>")
        out.append("</div>")
    return "".join(out) + "</body></html>"


RENDER_JS = r"""
const { chromium } = require('playwright');
const [html, pdf, pngdir] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1000, height: 1400 }, deviceScaleFactor: 2 });
  await pg.goto('file://' + html); await pg.evaluate(() => document.fonts.ready);
  const res = await pg.evaluate(() => {
    const over = e => e.scrollHeight > e.clientHeight + 1;
    const fr = [...document.querySelectorAll('.tf[data-thread]')];
    for (let i = 0; i < fr.length - 1; i++) { const a = fr[i], c = fr[i + 1];
      while (over(a) && a.children.length > 1) c.prepend(a.lastElementChild); }
    const bad = [...document.querySelectorAll('.tf')].filter(e => e.scrollHeight > e.clientHeight + 3).map(e => e.dataset.name);
    const last = fr[fr.length - 1]; const lc = last.lastElementChild; const slack = last.getBoundingClientRect().bottom - lc.getBoundingClientRect().bottom;
    const cols = fr.map(f => [...f.querySelectorAll('.hang')].map(h => h.textContent.trim()).join(','));
    return { bad, slackPx: slack, cols };
  });
  await pg.pdf({ path: pdf, printBackground: true, preferCSSPageSize: true });
  const els = await pg.$$('.pg'); let n = 1;
  for (const el of els) await el.screenshot({ path: `${pngdir}/page-${n++}.png` });
  console.log(JSON.stringify(res)); await b.close();
})();
"""


def load_month(spec_path):
    s = importlib.util.spec_from_file_location("month", spec_path); month = importlib.util.module_from_spec(s); s.loader.exec_module(month)
    return month


def render(pages, out, name, png="png"):
    """Write <name>.idml + preview html/pdf + png/page-N.png; return the fit report."""
    os.makedirs(os.path.join(out, png), exist_ok=True)
    DiaryIDML(pages, name).build(os.path.join(out, name + ".idml"))
    hp = os.path.abspath(os.path.join(out, name + "_preview.html"))
    fonts = os.path.join(os.path.dirname(HERE), "fonts")
    open(hp, "w").write(preview_html(pages, "file://" + fonts))
    js = os.path.join(out, ".render.cjs"); open(js, "w").write(RENDER_JS)
    r = subprocess.run(["node", js, hp, os.path.abspath(os.path.join(out, name + "_preview.pdf")),
                        os.path.abspath(os.path.join(out, png))], capture_output=True, text=True)
    os.remove(js)
    if r.returncode: sys.exit(r.stderr)
    return json.loads(r.stdout.strip().splitlines()[-1])


def main():
    spec_path, out = sys.argv[1], sys.argv[2]
    month = load_month(spec_path)
    res = render(build_pages(month), out, month.DOC_NAME)
    print("Written to", out)
    print("Days per column:", " | ".join(res["cols"]))
    print(f"Spare space at end of last column: {res['slackPx'] * 25.4 / 96:.1f} mm")
    print("Overset frames:", res["bad"] or "none")


if __name__ == "__main__":
    main()
