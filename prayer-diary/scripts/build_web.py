"""Build the interactive "Pray today" web version of a month's prayer diary.

Writes two files into out/web/:
  <month>-squarespace.html   paste the whole file into a Squarespace Code Block
  <month>-preview.html       the same block on a plain page, for checking

Personal requests are replaced by the month file's WEB_OVERRIDES (day -> prompt),
so they stay in print only.

Usage:  python scripts/build_web.py january_2027.py out/
"""
import calendar, html, importlib.util, json, os, sys

ARCHIVE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "archive.json")
PRAYERMATE_URL = "https://praynow4.org/prisonfellowshipscotland"

CSS = """
#pfs-pd{--navy:#0E497C;--yellow:#F9C438;--pale:#E9EEF6;--ink:#1F2428;--muted:#5B6470;
  font-family:Poppins,system-ui,-apple-system,"Segoe UI",Arial,sans-serif;color:var(--ink);max-width:680px;margin:0 auto;line-height:1.6}
#pfs-pd *{box-sizing:border-box}
#pfs-pd [hidden]{display:none!important}
#pfs-pd .pd-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
#pfs-pd .pd-month{font-weight:600;color:var(--navy);font-size:15px;margin:0 0 14px}
#pfs-pd .pd-card{background:#fff;border:1px solid var(--pale);border-top:6px solid var(--yellow);border-radius:14px;padding:30px 32px 28px;box-shadow:0 1px 2px rgba(14,73,124,.06)}
#pfs-pd .pd-date{display:flex;align-items:baseline;gap:14px;margin:0}
#pfs-pd .pd-num{font-weight:700;font-size:56px;line-height:1;color:var(--navy);letter-spacing:-.02em}
#pfs-pd .pd-day{font-weight:700;font-size:28px;color:var(--navy);line-height:1.25;letter-spacing:-.01em}
#pfs-pd .pd-label{display:block;font-weight:500;font-size:16px;color:var(--muted);letter-spacing:0;margin-top:2px}
#pfs-pd .pd-today{display:inline-block;margin:0 0 12px;font-size:13px;font-weight:600;color:var(--navy);background:var(--pale);border-radius:99px;padding:3px 12px}
#pfs-pd .pd-text{font-size:20px;font-weight:400;line-height:1.65;margin:20px 0 0}
#pfs-pd .pd-nav{display:flex;justify-content:space-between;gap:10px;margin:18px 0 0;flex-wrap:wrap}
#pfs-pd button,#pfs-pd .pd-btn{font:inherit;font-size:15px;font-weight:600;cursor:pointer;border-radius:99px;padding:10px 20px;text-decoration:none;display:inline-flex;align-items:center;gap:6px;min-height:44px}
#pfs-pd .pd-ghost{background:#fff;color:var(--navy);border:1.5px solid var(--navy)}
#pfs-pd .pd-ghost:hover{background:var(--pale)}
#pfs-pd .pd-ghost[disabled]{opacity:.35;cursor:default;background:#fff}
#pfs-pd .pd-solid{background:var(--navy);color:#fff;border:1.5px solid var(--navy)}
#pfs-pd .pd-solid:hover{background:#0a3a63}
#pfs-pd button:focus-visible,#pfs-pd a:focus-visible,#pfs-pd summary:focus-visible{outline:3px solid var(--yellow);outline-offset:2px}
#pfs-pd .pd-note{font-size:14px;color:var(--muted);margin:10px 0 0}
#pfs-pd details{margin:28px 0 0;border-top:1px solid var(--pale);padding-top:18px}
#pfs-pd summary{cursor:pointer;font-weight:600;color:var(--navy);font-size:16px;list-style:none;display:flex;justify-content:space-between;align-items:center}
#pfs-pd summary::-webkit-details-marker{display:none}
#pfs-pd summary::after{content:"+";font-size:24px;font-weight:400;line-height:1}
#pfs-pd details[open] summary::after{content:"\\2212"}
#pfs-pd ol{list-style:none;margin:14px 0 0;padding:0}
#pfs-pd li{border-top:1px solid var(--pale)}
#pfs-pd li button{all:unset;box-sizing:border-box;display:grid;grid-template-columns:44px 1fr;gap:8px;width:100%;padding:14px 8px;cursor:pointer;border-radius:8px;font-size:15px;line-height:1.55}
#pfs-pd li button:hover{background:#F6F8FB}
#pfs-pd li button[aria-current="true"]{background:var(--pale)}
#pfs-pd li .n{font-weight:700;color:var(--navy);font-size:20px;line-height:1.2}
#pfs-pd li .w{font-weight:600;color:var(--navy)}
#pfs-pd .pd-more{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:28px 0 0}
#pfs-pd .pd-panel{border-radius:14px;padding:22px 24px}
#pfs-pd .pd-panel h3{margin:0 0 6px;font-size:18px;font-weight:700;line-height:1.3}
#pfs-pd .pd-panel p{margin:0 0 14px;font-size:15px}
#pfs-pd .pd-pm{background:var(--navy);color:#fff}
#pfs-pd .pd-pm h3{color:#fff}
#pfs-pd .pd-pm .pd-btn{background:var(--yellow);color:var(--navy);border:0}
#pfs-pd .pd-print{background:var(--pale)}
#pfs-pd .pd-print h3{color:var(--navy)}
#pfs-pd .pd-dl{display:flex;flex-direction:column;align-items:flex-start;gap:10px}
#pfs-pd .pd-arch{margin:40px 0 0;border-top:1px solid var(--pale);padding-top:22px}
#pfs-pd .pd-arch h3{margin:0 0 4px;font-size:20px;font-weight:700;color:var(--navy)}
#pfs-pd .pd-arch>p{margin:0 0 16px;font-size:15px;color:var(--muted)}
#pfs-pd .pd-arch h4{margin:18px 0 6px;font-size:16px;font-weight:600;color:var(--navy)}
#pfs-pd .pd-arch ul{list-style:none;margin:0;padding:0}
#pfs-pd .pd-arch li{display:grid;grid-template-columns:minmax(0,1fr) auto 6.8em;align-items:center;gap:0 18px;padding:9px 0;border-top:1px solid var(--pale);font-size:16px}
#pfs-pd .pd-arch li>span{font-weight:500}
#pfs-pd .pd-arch li a{color:var(--navy);font-weight:600;text-underline-offset:3px;min-height:32px;display:inline-flex;align-items:center}
#pfs-pd blockquote{margin:30px 0 0;padding:0 0 0 18px;border-left:4px solid var(--yellow)}
#pfs-pd blockquote p{margin:0;font-style:italic;font-weight:500;color:var(--navy);font-size:18px;line-height:1.55}
#pfs-pd blockquote cite{display:block;margin-top:6px;font-style:normal;font-size:14px;color:var(--muted)}
@media (max-width:560px){#pfs-pd .pd-card{padding:24px 20px}#pfs-pd .pd-text{font-size:18px}#pfs-pd .pd-day{font-size:24px}
  #pfs-pd .pd-more{grid-template-columns:1fr}#pfs-pd .pd-nav button{flex:1 1 40%;justify-content:center}#pfs-pd #pd-jump{order:3;flex-basis:100%}}
"""

HTML = """
<div id="pfs-pd" aria-label="Prayer diary">
  <p class="pd-month" id="pd-month"></p>
  <div class="pd-card" aria-live="polite">
    <span class="pd-today" id="pd-today" hidden>Today</span>
    <h2 class="pd-date"><span class="pd-day" id="pd-day"></span></h2>
    <p class="pd-text" id="pd-text"></p>
  </div>
  <div class="pd-nav">
    <button type="button" class="pd-ghost" id="pd-prev">&larr; Previous day</button>
    <button type="button" class="pd-solid" id="pd-jump" hidden>Back to today</button>
    <button type="button" class="pd-ghost" id="pd-next">Next day &rarr;</button>
  </div>
  <p class="pd-note" id="pd-note" hidden></p>
  <details id="pd-all"><summary>See the whole month</summary><ol id="pd-list"></ol></details>
  <div class="pd-more">
    <div class="pd-panel pd-pm"><h3>Pray every day</h3><p>Get a daily reminder on your phone with PrayerMate.</p>
      <a class="pd-btn" href="%(pm)s" target="_blank" rel="noopener">Open PrayerMate</a></div>
    <div class="pd-panel pd-print"><h3>Prefer paper?</h3><p>Print this month&rsquo;s diary or share it with your church.</p>
      <div class="pd-dl"><a class="pd-btn pd-solid" id="pd-pdf" href="%(pdf)s" target="_blank" rel="noopener">Download the diary (PDF)</a>
      <a class="pd-btn pd-ghost" id="pd-large" href="%(large)s" target="_blank" rel="noopener">Large print version (PDF)</a></div></div>
  </div>
  <blockquote><p id="pd-verse"></p><cite id="pd-ref"></cite></blockquote>
%(archive)s
</div>
"""

JS = r"""
(function () {
  // Every month in the block; the page shows the one that contains today's date,
  // so a block pasted before the 1st switches over by itself at midnight.
  var M = __DATA__;
  var root = document.getElementById('pfs-pd'); if (!root) return;
  var $ = function (id) { return document.getElementById(id); };
  var now = new Date(), key = function (m) { return m.year * 12 + m.month; }, nk = now.getFullYear() * 12 + now.getMonth() + 1;
  var D = M.filter(function (m) { return key(m) === nk; })[0]
       || (nk < key(M[0]) ? M[0] : M[M.length - 1]);
  $('pd-pdf').href = D.pdf; $('pd-large').href = D.large;
  root.querySelectorAll('.pd-arch li[data-ym]').forEach(function (li) { if (+li.dataset.ym === key(D)) li.hidden = true; });
  var inMonth = now.getFullYear() === D.year && now.getMonth() + 1 === D.month;
  var today = inMonth ? now.getDate() : null;
  var fromHash = parseInt((location.hash.match(/^#day-(\d+)$/) || [])[1], 10);
  var cur = fromHash >= 1 && fromHash <= D.days.length ? fromHash : (today || 1);
  $('pd-month').textContent = 'Prayer diary \u00b7 ' + D.monthName + ' ' + D.year;
  $('pd-verse').textContent = D.verse; $('pd-ref').textContent = D.verseRef;
  if (!inMonth) {
    var before = now < new Date(D.year, D.month - 1, 1);
    $('pd-note').hidden = false;
    $('pd-note').textContent = before ? 'This diary starts on 1 ' + D.monthName + '. Here is a look ahead.'
                                      : 'This is the diary for ' + D.monthName + ' ' + D.year + '.';
  }
  var list = $('pd-list');
  D.days.forEach(function (d) {
    var li = document.createElement('li'), b = document.createElement('button');
    b.type = 'button'; b.dataset.day = d.day;
    b.innerHTML = '<span class="n"></span><span><span class="w"></span> <span class="t"></span></span>';
    b.querySelector('.n').textContent = d.day;
    b.querySelector('.w').textContent = d.weekday + (d.label ? ' \u00b7 ' + d.label : '');
    b.querySelector('.t').textContent = d.text;
    b.addEventListener('click', function () { show(d.day); root.scrollIntoView({ behavior: 'smooth', block: 'start' }); });
    li.appendChild(b); list.appendChild(li);
  });
  function show(n) {
    cur = n; var d = D.days[n - 1];
    $('pd-day').innerHTML = ''; $('pd-day').appendChild(document.createTextNode(d.weekday + ' ' + d.day + ' ' + D.monthName));
    if (d.label) { var s = document.createElement('span'); s.className = 'pd-label'; s.textContent = d.label; $('pd-day').appendChild(s); }
    $('pd-text').textContent = d.text;
    $('pd-today').hidden = n !== today;
    $('pd-jump').hidden = !today || n === today;
    $('pd-prev').disabled = n === 1; $('pd-next').disabled = n === D.days.length;
    list.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-current', String(+b.dataset.day === n)); });
    if (history.replaceState) history.replaceState(null, '', '#day-' + n);
  }
  $('pd-prev').addEventListener('click', function () { if (cur > 1) show(cur - 1); });
  $('pd-next').addEventListener('click', function () { if (cur < D.days.length) show(cur + 1); });
  $('pd-jump').addEventListener('click', function () { show(today); });
  root.addEventListener('keydown', function (e) {
    if (e.target.closest('summary')) return;
    if (e.key === 'ArrowLeft' && cur > 1) show(cur - 1);
    if (e.key === 'ArrowRight' && cur < D.days.length) show(cur + 1);
  });
  show(cur);
})();
"""


def archive_html(past):
    if not past:
        return ""
    out = ['<section class="pd-arch" aria-labelledby="pd-arch-h"><h3 id="pd-arch-h">Previous prayer diaries</h3>'
           '<p>Earlier months, to read again or catch up on.</p>']
    for year in sorted({a["year"] for a in past}, reverse=True):
        out.append(f"<h4>{year}</h4><ul>")
        for a in (a for a in past if a["year"] == year):
            mn = calendar.month_name[a["month"]]
            links = f'<a href="{html.escape(a["pdf"])}" target="_blank" rel="noopener">Diary<span class="pd-sr"> for {mn} {year}</span></a>'
            if a.get("large"):
                links += f' <a href="{html.escape(a["large"])}" target="_blank" rel="noopener">Large print<span class="pd-sr"> for {mn} {year}</span></a>'
            else:
                links += "<i></i>"
            out.append(f'<li data-ym="{year * 12 + a["month"]}"><span>{mn}</span>{links}</li>')
        out.append("</ul>")
    return "".join(out) + "</section>"


def month_data(m):
    over = getattr(m, "WEB_OVERRIDES", {})
    days = [dict(day=d, weekday=calendar.day_name[calendar.weekday(m.YEAR, m.MONTH, d)], label=label, text=over.get(d, text))
            for d, label, text in m.DAYS]
    return dict(year=m.YEAR, month=m.MONTH, monthName=calendar.month_name[m.MONTH], days=days,
                verse=m.VERSE, verseRef=m.VERSE_REF, pdf=getattr(m, "PDF_URL", "#"), large=getattr(m, "LARGE_PRINT_URL", "#"),
                overrides=sorted(over))


def main():
    """build_web.py <month file> [<next month file> ...] <out dir>

    Give more than one month to hand over by itself: the block shows whichever
    month contains the visitor's date, so it can be pasted in before the 1st.
    """
    *specs, out = sys.argv[1:]
    ms = []
    for sp in specs:
        s = importlib.util.spec_from_file_location("month", sp); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
        ms.append(month_data(m))
    ms.sort(key=lambda d: (d["year"], d["month"]))
    last = ms[-1]
    js = JS.replace("__DATA__", json.dumps(ms, ensure_ascii=False).replace("</", "<\\/"))
    arch = json.load(open(ARCHIVE)) if os.path.exists(ARCHIVE) else []
    built = {(d["year"], d["month"]) for d in ms}
    arch = [a for a in arch if (a["year"], a["month"]) not in built]
    arch += [dict(year=d["year"], month=d["month"], pdf=d["pdf"], large=d["large"]) for d in ms]
    arch.sort(key=lambda a: (a["year"], a["month"]), reverse=True)
    json.dump(arch, open(ARCHIVE, "w"), indent=2)
    # every month before the newest is listed; the one on screen is hidden by the script
    past = [a for a in arch if (a["year"], a["month"]) < (last["year"], last["month"])]
    names = " and ".join(f"{d['monthName']} {d['year']}" for d in ms)
    block = (f"<!-- PFS prayer diary, {names}. Paste this whole block into a Squarespace Code Block. -->\n"
             f"<style>{CSS}</style>\n{HTML % dict(pm=PRAYERMATE_URL, pdf=last['pdf'], large=last['large'], archive=archive_html(past))}\n<script>{js}</script>\n")
    wd = os.path.join(out, "web"); os.makedirs(wd, exist_ok=True)
    slug = f"{last['monthName'].lower()}-{last['year']}"
    open(os.path.join(wd, f"{slug}-squarespace.html"), "w").write(block)
    fonts = "".join(f"@font-face{{font-family:Poppins;font-weight:{w};font-style:{st};src:url('../../fonts/poppins-latin-{w}-{st}.woff2')}}"
                    for w in (300, 400, 500, 600, 700) for st in ("normal", "italic"))
    page = (f"<!doctype html><html lang='en-GB'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>Prayer diary · {last['monthName']} {last['year']} (preview)</title><style>{fonts}body{{margin:0;padding:48px 20px;background:#FAFAF7}}</style>"
            f"</head><body>{block}</body></html>")
    open(os.path.join(wd, f"{slug}-preview.html"), "w").write(page)
    print("Written:", os.path.join(wd, f"{slug}-squarespace.html"), f"({len(block) // 1024} KB), months:", names)
    for d in ms:
        print(f"  {d['monthName']}: web overrides for days {d['overrides'] or 'none'}")


if __name__ == "__main__":
    main()
