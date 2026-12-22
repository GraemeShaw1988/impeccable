"""Build the Squarespace code block for pfscotland.org/newsletters from issues.json.
Usage: python build.py   -> out/newsletters-squarespace.html (paste in) and out/newsletters-preview.html"""
import base64, html, json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open("issues.json")); L = D["latest"]; e = html.escape
img = lambda n: "data:image/webp;base64," + base64.b64encode(open(f"covers/{n}.webp", "rb").read()).decode()
CSS = """
#pfs-nl{--navy:#035495;--yellow:#FCC738;--ink:#384148;font-family:Poppins,"Helvetica Neue",Arial,sans-serif;color:var(--ink);font-weight:400;font-size:17px;line-height:1.6;max-width:1200px;margin:0 auto;text-align:left}
#pfs-nl *{box-sizing:border-box}
#pfs-nl h1,#pfs-nl h2,#pfs-nl h3,#pfs-nl p,#pfs-nl ol,#pfs-nl ul{margin:0;padding:0;font-family:inherit;letter-spacing:0;text-transform:none;text-align:left}
#pfs-nl ol,#pfs-nl ul{list-style:none}
#pfs-nl li{margin:0;padding:0}
#pfs-nl h1,#pfs-nl h2,#pfs-nl h3,#pfs-nl p{opacity:1!important;transform:none!important;visibility:visible!important}
#pfs-nl p,#pfs-nl .nl-sub,#pfs-nl .nl-pg{font-weight:400}
#pfs-nl a{text-decoration:none;background:none}
#pfs-nl h1{font-size:clamp(34px,4.6vw,52px);line-height:1.12;font-weight:700;color:var(--navy)}
#pfs-nl .nl-intro{margin:14px 0 36px;max-width:60ch;font-size:19px;color:var(--ink)}
#pfs-nl .nl-latest{display:grid;grid-template-columns:5fr 7fr}
#pfs-nl .nl-cover{background:var(--yellow);padding:44px 40px 32px;display:flex;flex-direction:column;justify-content:center}
#pfs-nl .nl-cover a{display:block;max-width:380px;width:100%;margin:0 auto}
#pfs-nl .nl-cover img{display:block;width:100%;height:auto;box-shadow:0 14px 30px -10px rgba(60,40,0,.55);transition:transform .25s ease}
#pfs-nl .nl-cover a:hover img{transform:translateY(-4px)}
#pfs-nl .nl-credit{max-width:380px;width:100%;margin:20px auto 0;font-size:14px;line-height:1.5;color:#1d2b36}
#pfs-nl .nl-inside{background:var(--navy);color:#fff;padding:44px 48px 40px}
#pfs-nl .nl-inside h2{font-size:clamp(28px,3.2vw,38px);line-height:1.15;font-weight:700;color:#fff}
#pfs-nl .nl-actions{display:flex;flex-wrap:wrap;gap:12px;margin:22px 0 26px}
#pfs-nl .nl-btn{display:inline-block;padding:13px 24px;font-size:16px;line-height:1.4;font-weight:600;border:2px solid var(--yellow);background:var(--yellow);color:#10314d}
#pfs-nl .nl-btn:hover{background:#fff;border-color:#fff}
#pfs-nl .nl-btn.nl-line{background:transparent;border-color:#fff;color:#fff}
#pfs-nl .nl-btn.nl-line:hover{background:#fff;color:var(--navy)}
#pfs-nl .nl-inside h3{font-size:18px;line-height:1.4;font-weight:600;color:var(--yellow);margin-bottom:6px}
#pfs-nl .nl-list a{display:grid;grid-template-columns:1fr auto;gap:0 20px;padding:9px 0;border-top:1px solid rgba(255,255,255,.28);color:#fff}
#pfs-nl .nl-list strong{font-weight:600;font-size:17px;line-height:1.4}
#pfs-nl .nl-list .nl-sub{grid-column:1;font-size:15px;line-height:1.45;color:#dce9f4}
#pfs-nl .nl-list .nl-pg{grid-column:2;grid-row:1;font-size:15px;line-height:1.6;color:#dce9f4;white-space:nowrap}
#pfs-nl .nl-list a:hover strong{text-decoration:underline;text-decoration-color:var(--yellow);text-decoration-thickness:2px;text-underline-offset:4px}
#pfs-nl .nl-past-h{font-size:clamp(24px,2.8vw,32px);line-height:1.2;font-weight:700;color:var(--navy);margin:64px 0 24px}
#pfs-nl .nl-past{display:grid;grid-template-columns:repeat(4,1fr);gap:36px 28px}
#pfs-nl .nl-past a{display:block;color:var(--navy);font-weight:600;font-size:17px;line-height:1.4}
#pfs-nl .nl-past img{display:block;width:100%;height:auto;aspect-ratio:1/1.414;object-fit:cover;border:1px solid #d5dde4;margin-bottom:12px;transition:transform .25s ease}
#pfs-nl .nl-past a:hover img{transform:translateY(-4px)}
#pfs-nl .nl-past a:hover span{text-decoration:underline;text-underline-offset:4px}
#pfs-nl a:focus-visible{outline:3px solid var(--navy);outline-offset:4px}
#pfs-nl .nl-inside a:focus-visible{outline-color:var(--yellow)}
#pfs-nl .nl-help{margin-top:44px;font-size:16px}
#pfs-nl .nl-help a{color:var(--navy);text-decoration:underline;text-underline-offset:3px}
@media(max-width:900px){#pfs-nl .nl-latest{grid-template-columns:1fr}#pfs-nl .nl-cover a,#pfs-nl .nl-credit{max-width:300px}}
@media(max-width:640px){#pfs-nl .nl-cover{padding:32px 24px 24px}#pfs-nl .nl-inside{padding:32px 24px}#pfs-nl .nl-past{grid-template-columns:1fr 1fr;gap:28px 18px}#pfs-nl .nl-btn{width:100%;text-align:center}#pfs-nl .nl-past-h{margin-top:48px}}
@media(prefers-reduced-motion:reduce){#pfs-nl img{transition:none!important}}
"""
T = 'target="_blank" rel="noopener"'
rows = "\n".join(f'<li><a href="{L["url"]}#page={p}" {T}><strong>{e(t)}</strong><span class="nl-sub">{e(s)}</span><span class="nl-pg">page {p}</span></a></li>' for p, t, s in L["contents"])
past = "\n".join(f'<li><a href="{i["url"]}" {T}><img src="{img(i["cover"])}" alt="" width="400" height="566" loading="lazy"><span>{e(i["title"])}</span></a></li>' for i in D["previous"])
block = f"""<!-- PFS newsletters page. Built from newsletters/issues.json -->
<style>{CSS}</style>
<div id="pfs-nl">
<h1>Newsletters</h1>
<p class="nl-intro">Stories, prayers and news from the work of Prison Fellowship Scotland. Read the latest issue of PFSHope, or look back through earlier ones.</p>
<section class="nl-latest" aria-labelledby="nl-latest-h">
<div class="nl-cover"><a href="{L["url"]}" {T}><img src="{img(L["cover"])}" alt="{e(L["alt"])}" width="720" height="1018"></a>
<p class="nl-credit">{L["credit"]}</p></div>
<div class="nl-inside"><h2 id="nl-latest-h">PFSHope, {e(L["title"])}</h2>
<div class="nl-actions"><a class="nl-btn" href="{L["url"]}" {T}>Read this issue</a><a class="nl-btn nl-line" href="{L["url"]}" download>Download (PDF, {L["size"]})</a></div>
<h3>Inside this issue</h3>
<ul class="nl-list">
{rows}
</ul></div>
</section>
<h2 class="nl-past-h">Previous issues</h2>
<ul class="nl-past">
{past}
</ul>
<p class="nl-help">Trouble opening a newsletter? Email <a href="mailto:office@pfscotland.org">office@pfscotland.org</a> and we’ll help.</p>
</div>
"""
open("out/newsletters-squarespace.html", "w").write(block)
# preview: links made absolute, Poppins embedded
F = "../prayer-diary/fonts/poppins-latin-%s-normal.woff2"
ff = "".join("@font-face{font-family:Poppins;font-weight:%s;src:url(data:font/woff2;base64,%s) format('woff2')}" % (w, base64.b64encode(open(F % w, "rb").read()).decode()) for w in (400, 600, 700) if os.path.exists(F % w))
open("out/newsletters-preview.html", "w").write(f"""<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PFS newsletters page preview</title><style>{ff}body{{margin:0;background:#fff;padding:48px 24px}}</style></head><body>{block.replace('href="/s/', 'href="https://www.pfscotland.org/s/')}</body></html>""")
print("block", len(block) // 1024, "KB")
