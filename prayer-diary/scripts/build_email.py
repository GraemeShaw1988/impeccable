"""Build the monthly prayer diary email (Mailchimp) from the month file.

    python scripts/build_email.py january_2027.py out/

Writes out/email/<month>-<year>-email.html. Paste it into Mailchimp as a
"Code your own" template. Every date links to that day on the web page.
"""
import calendar, datetime, html, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from build_diary import load_month

PAGE = "https://www.pfscotland.org/monthly-prayer-diary"
NAVY, YELLOW, PALE, INK, MUTED, BG = "#035495", "#FCC738", "#E9EEF6", "#384148", "#5B6470", "#F2F4F6"
FONT = "Poppins, Arial, Helvetica, sans-serif"
CDN = "https://7qabcloxlneosenp-xqnpyfyzta1rayp118pljmi-eg.canva-cdn.email/"
E = html.escape


def p(text, size=16, lh=26, color=INK, weight=400, margin="0 0 16px 0"):
    return (f'<p style="margin:{margin}; font-family:{FONT}; font-size:{size}px; line-height:{lh}px; '
            f'font-weight:{weight}; color:{color};">{text}</p>')


def row(inner, pad="0 44px 32px 44px", bg="#FFFFFF"):
    return (f'<tr><td class="pad" bgcolor="{bg}" style="background-color:{bg}; padding:{pad}; '
            f'font-family:{FONT};">\n{inner}\n</td></tr>\n')


def button(label, href, fill, text, border=None, cls="btn"):
    border = border or fill
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" class="{cls}"><tr>'
            f'<td bgcolor="{fill}" style="background-color:{fill}; border:2px solid {border};">'
            f'<a href="{href}" target="_blank" style="display:block; padding:13px 26px; font-family:{FONT}; '
            f'font-size:16px; line-height:20px; font-weight:600; color:{text}; text-decoration:none; '
            f'text-align:center;">{label}</a></td></tr></table>')


def rule():
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 14px 0;">'
            f'<tr><td width="48" height="4" bgcolor="{YELLOW}" style="width:48px; height:4px; '
            f'background-color:{YELLOW}; font-size:0; line-height:0;">&nbsp;</td></tr></table>')


def day_url(d):
    return f"{PAGE}#day-{d}"


def calendar_grid(m, marked):
    weeks = calendar.Calendar(firstweekday=0).monthdayscalendar(m.YEAR, m.MONTH)
    head = "".join(f'<td align="center" style="padding:0 0 8px 0; font-family:{FONT}; font-size:12px; '
                   f'line-height:16px; font-weight:500; color:{MUTED};">{d}</td>'
                   for d in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    rows = []
    for w in weeks:
        cells = []
        for d in w:
            if not d:
                cells.append('<td class="cal" style="padding:2px;">&nbsp;</td>'); continue
            hi = d in marked
            fill, col = (YELLOW, NAVY) if hi else (PALE, NAVY)
            cells.append(
                f'<td class="cal" align="center" style="padding:2px;">'
                f'<a href="{day_url(d)}" target="_blank" aria-label="{d} {E(m.MONTH_NAME)}" '
                f'style="display:block; background-color:{fill}; padding:10px 0; font-family:{FONT}; '
                f'font-size:15px; line-height:20px; font-weight:600; color:{col}; text-decoration:none;">{d}</a></td>')
        rows.append("<tr>" + "".join(cells) + "</tr>")
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
            f'style="table-layout:fixed;"><tr>{head}</tr>{"".join(rows)}</table>')


def highlights(m):
    out = []
    for d, title in m.EMAIL_HIGHLIGHTS:
        wd = datetime.date(m.YEAR, m.MONTH, d).strftime("%A")
        out.append(
            f'<tr><td width="64" valign="top" style="width:64px; padding:0 14px 14px 0;">'
            f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td width="56" align="center" bgcolor="{YELLOW}" style="width:56px; background-color:{YELLOW}; padding:8px 0;">'
            f'<a href="{day_url(d)}" target="_blank" style="font-family:{FONT}; font-size:22px; line-height:24px; '
            f'font-weight:700; color:{NAVY}; text-decoration:none;">{d}</a></td></tr></table></td>'
            f'<td valign="top" style="padding:2px 0 14px 0; font-family:{FONT};">'
            f'<a href="{day_url(d)}" target="_blank" style="font-family:{FONT}; font-size:16px; line-height:22px; '
            f'font-weight:600; color:{NAVY}; text-decoration:none;">{E(title)}</a><br>'
            f'<span style="font-family:{FONT}; font-size:14px; line-height:22px; color:{MUTED};">{wd} {d} {m.MONTH_NAME} · '
            f'<a href="{day_url(d)}" target="_blank" style="color:{NAVY}; text-decoration:underline; white-space:nowrap;">Read the prayer</a></span>'
            f'</td></tr>')
    return ('<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">'
            + "".join(out) + "</table>")


def build(m):
    m.MONTH_NAME = calendar.month_name[m.MONTH]
    mn, yr = m.MONTH_NAME, m.YEAR
    marked = {d for d, _ in m.EMAIL_HIGHLIGHTS}
    opening = "".join(p(E(t)) for t in m.EMAIL_OPENING)
    greet = p(f"*|IF:FNAME|*Dear *|FNAME|*,*|ELSE:|*Dear friend,*|END:IF|*", color=NAVY, weight=500)

    body = ""
    # Hero (live text, so it reads with images off)
    body += (f'<tr><td class="pad" bgcolor="{NAVY}" style="background-color:{NAVY}; padding:8px 44px 36px 44px; font-family:{FONT};">'
             f'{rule()}'
             f'<h1 class="h-big" style="margin:0; font-family:{FONT}; font-size:46px; line-height:52px; font-weight:700; color:#FFFFFF;">'
             f'Prayer diary</h1>'
             f'{p(f"{mn} {yr}", size=24, lh=32, color=YELLOW, weight=600, margin="0 0 12px 0")}'
             f'{p("A prayer for every day of the month, for people in prison, their families and everyone who serves them.", size=16, lh=24, color="#FFFFFF", margin="0")}'
             f'</td></tr>\n')
    body += row(greet + opening, pad="32px 44px 12px 44px")

    # Main ask
    cta = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{PALE}" style="background-color:{PALE};">'
           f'<tr><td style="padding:26px; font-family:{FONT};">'
           f'{p("Pray today", size=22, lh=30, color=NAVY, weight=600, margin="0 0 6px 0")}'
           f'{p("Open the diary on our website and it shows today’s prayer. You can move through the month from there.", margin="0 0 18px 0")}'
           f'{button("Read today’s prayer", PAGE, YELLOW, NAVY, cls="btn-full")}'
           f'{p("Prefer paper?", size=15, lh=22, color=NAVY, weight=600, margin="22px 0 10px 0")}'
           f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
           f'<td class="btn-stack" valign="top" style="padding:0 12px 0 0;">{button("Download the diary", m.PDF_URL, NAVY, "#FFFFFF")}</td>'
           f'<td class="btn-stack" valign="top">{button("Large print version", m.LARGE_PRINT_URL, "#FFFFFF", NAVY, border=NAVY)}</td>'
           f'</tr></table></td></tr></table>')
    body += row(cta)

    # Pick a day
    cal = (f'{rule()}{p("Pick a day", size=22, lh=30, color=NAVY, weight=600, margin="0 0 6px 0")}'
           f'{p("Tap any date to read that day’s prayer. The yellow dates have a particular event to pray for.", size=15, lh=24, margin="0 0 16px 0")}'
           f'{calendar_grid(m, marked)}')
    body += row(cal)

    # Highlights
    body += row(f'{rule()}{p(f"This month we pray for", size=22, lh=30, color=NAVY, weight=600, margin="0 0 16px 0")}{highlights(m)}',
                pad="0 44px 20px 44px")

    # Verse
    verse = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
             f'<td width="4" bgcolor="{YELLOW}" style="width:4px; background-color:{YELLOW}; font-size:0; line-height:0;">&nbsp;</td>'
             f'<td style="padding:4px 0 4px 20px; font-family:{FONT};">'
             f'{p("“" + E(m.VERSE) + "”", size=18, lh=28, color=NAVY, weight=500, margin="0 0 8px 0")}'
             f'{p(E(m.VERSE_REF), size=14, lh=20, color=MUTED, margin="0")}</td></tr></table>')
    body += row(verse)

    # Get involved: reply and share
    def card(title, text, side):
        return (f'<td class="stack" width="50%" valign="top" style="width:50%; padding:{side};">'
                f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{BG}" style="background-color:{BG};">'
                f'<tr><td class="card" style="padding:22px; font-family:{FONT};">'
                f'{p(title, size=18, lh=26, color=NAVY, weight=600, margin="0 0 8px 0")}{p(text, size=15, lh=24, margin="0")}'
                f'</td></tr></table></td>')
    cards = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="table-layout:fixed;"><tr>'
             + card("Something we can pray for?", "Reply to this email with a prayer request, or tell us how you pray with the diary. We read every reply.", "0 8px 0 0")
             + card("Pray with others", "Forward this email to your church, prayer group or a friend, or print the diary for your notice board.", "0 0 0 8px")
             + '</tr></table>')
    body += row(cards)

    # PrayerMate
    steps = "".join(
        f'<tr><td width="40" valign="top" style="width:40px; padding:0 0 10px 0;">'
        f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td width="28" height="28" align="center" '
        f'bgcolor="{NAVY}" style="width:28px; height:28px; background-color:{NAVY}; font-family:{FONT}; font-size:14px; '
        f'line-height:28px; font-weight:600; color:#FFFFFF;">{i}</td></tr></table></td>'
        f'<td valign="top" style="padding:3px 0 10px 0; font-family:{FONT}; font-size:15px; line-height:22px; color:{INK};">{t}</td></tr>'
        for i, t in enumerate([f'Download PrayerMate from the App Store or Google Play',
                               f'Tap <strong style="color:{NAVY};">Add +</strong>, then <strong style="color:{NAVY};">Wider Society</strong>',
                               f'Tap <strong style="color:{NAVY};">Prison Fellowship Scotland</strong>'], 1))
    pm = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border:2px solid {PALE};">'
          f'<tr><td style="padding:24px 26px; font-family:{FONT};">'
          f'<img src="{CDN}0875fe5bd3a6ff5722fbe6cc8a682950.png" width="150" alt="PrayerMate" style="width:150px; height:auto; margin:0 0 14px 0;">'
          f'{p("Get a daily reminder", size=20, lh=28, color=NAVY, weight=600, margin="0 0 6px 0")}'
          f'{p("PrayerMate brings up a prayer for people in Scotland’s prisons each day.", size=15, lh=24, margin="0 0 14px 0")}'
          f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{steps}</table>'
          f'{p(f"Or go straight to <a href=\"https://praynow4.org/prisonfellowshipscotland\" target=\"_blank\" style=\"color:{NAVY}; text-decoration:underline;\">praynow4.org/<wbr>prisonfellowshipscotland</a>", size=14, lh=22, margin="6px 0 0 0")}'
          f'</td></tr></table>')
    body += row(pm)

    body += row(p("Thank you for standing with us in prayer.", margin="0 0 16px 0") + p("Every blessing,", margin="0"), pad="0 44px 16px 44px")
    return TEMPLATE.replace("{{SUBJECT}}", E(m.EMAIL_SUBJECT)).replace("{{PREVIEW}}", E(m.EMAIL_PREVIEW)).replace("{{BODY}}", body)


TEMPLATE = open(os.path.join(os.path.dirname(__file__), "email_template.html")).read()


def main():
    m = load_month(sys.argv[1]); out = os.path.join(sys.argv[2], "email"); os.makedirs(out, exist_ok=True)
    name = f"{calendar.month_name[m.MONTH].lower()}-{m.YEAR}-email.html"
    open(os.path.join(out, name), "w").write(build(m))
    print("Written:", os.path.join(out, name))


if __name__ == "__main__":
    main()
