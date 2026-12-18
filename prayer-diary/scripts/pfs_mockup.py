"""PFS Hope newsletter mock-up builder.

One layout spec (pages of boxes, picture frames and text frames, in mm from the
trim top-left of each A5 page) is written out two ways:
  * an IDML package that Affinity Publisher / Affinity (Layout) opens directly,
    with CMYK swatches, paragraph + character styles, master pages with live
    page-number folios, layers, threaded text frames and named picture frames;
  * an HTML preview of true spreads, rendered to PDF/PNG with Playwright, that
    also reports text frames whose copy overflows (overset).

Usage:  python pfs_mockup.py spec_module.py out_dir
The spec module defines PAGES (list of Page) and DOC_NAME. Items on the left
page of a spread may extend to x=298 to cross the spine onto the right page.
Needs Python 3.10+, playwright + Chromium (preview), Poppins installed.
"""
import html, math, os, re, sys, zipfile, importlib.util
from dataclasses import dataclass, field, replace

PT = 72 / 25.4
PW, PH, BLEED = 148.0, 210.0, 2.0

# ---------------------------------------------------------------- swatches
SWATCHES = {  # name: (C, M, Y, K), preview hex
    "PFS Navy": ((98, 43, 0, 42), "#0E497C"),
    "PFS Yellow": ((0, 21, 78, 1), "#F9C438"),
    "PFS Royal Blue": ((76, 33, 0, 0), "#24519B"),
    "PFS Pale Blue": ((10, 4.4, 0, 4.3), "#DCE3EF"),
    "PFS Cream": ((0, 2, 6, 0), "#FDF9F0"),
    "Caption Grey": ((0, 0, 0, 60), "#6D6E71"),
    "Placeholder Grey": ((0, 0, 0, 12), "#E3E3E3"),
}
HEX = {k: v[1] for k, v in SWATCHES.items()}
HEX.update({"Black": "#000000", "Paper": "#FFFFFF", "None": "transparent"})

def col_ref(name):
    if name in (None, "None"):
        return "Swatch/None"
    return f"Color/{name}"

# ---------------------------------------------------------------- styles
# size/lead in pt; sb/sa in pt; track in 1/1000 em
D = dict(font="Poppins", fs="Light", size=9, lead=10.75, color="Black", align="left",
         sb=0, sa=0, caps=False, track=0, drop=0, hyph=True, li=0, fi=0)
PSTYLES = {
    "Body": dict(sa=4.5),
    "Body Drop Cap": dict(sa=4.5, drop=2),
    "Body 12": dict(lead=12, sa=6),
    "Body 12 Drop Cap": dict(lead=12, sa=6, drop=2),
    "Standfirst": dict(fs="SemiBold", sa=4.5),
    "Kicker": dict(fs="SemiBold", size=7.5, lead=9, color="PFS Navy", caps=True, track=50, hyph=False),
    "Headline": dict(fs="Bold", size=22, lead=24, color="PFS Navy", hyph=False),
    "Headline Light": dict(fs="Light", size=22, lead=24, color="PFS Navy", hyph=False),
    "Dek": dict(fs="Light Italic", size=10.5, lead=13, color="PFS Navy", hyph=False),
    "Subhead": dict(fs="SemiBold Italic", color="PFS Navy", sb=5.5, sa=1.5, hyph=False),
    "Pull Quote": dict(fs="SemiBold Italic", size=12, lead=15, color="PFS Navy", align="center", hyph=False),
    "Feature Quote": dict(fs="SemiBold Italic", size=15, lead=18.5, color="PFS Navy", align="center", hyph=False),
    "Quote Mark": dict(fs="Medium", size=51, lead=51, color="PFS Yellow", hyph=False),
    "Card Label": dict(fs="SemiBold", size=7.5, lead=9, color="PFS Navy", caps=True, track=30, sa=1.5, hyph=False),
    "Card Quote": dict(fs="Italic", size=8, lead=10.5, color="PFS Navy", sa=2),
    "Card Body": dict(size=8, lead=10.5, sa=2),
    "Card Note": dict(fs="Light Italic", size=7, lead=9, color="Caption Grey"),
    "Bullet": dict(size=8, lead=10.5, sa=2, li=8, fi=-8),
    "Poem": dict(fs="Light Italic", size=9, lead=13, hyph=False),
    "Poem Reversed": dict(fs="Light Italic", size=9, lead=13, color="Paper", hyph=False),
    "Attribution": dict(fs="Italic", sb=2),
    "Signature Name": dict(fs="SemiBold", sb=8),
    "Signature Role": dict(),
    "Panel Label": dict(fs="SemiBold", size=7.5, lead=9, color="PFS Yellow", caps=True, track=50, sa=2, hyph=False),
    "Panel Heading": dict(fs="Bold", size=20, lead=22, color="PFS Yellow", hyph=False),
    "Panel Heading Light": dict(fs="Light", size=20, lead=22, color="Paper", hyph=False, sa=4),
    "Panel Body": dict(fs="Regular", size=8.5, lead=11, color="Paper", sa=3),
    "Panel Bullet": dict(fs="Regular", size=8.5, lead=11, color="Paper", sa=2, li=8, fi=-8),
    "Panel Quote": dict(fs="Italic", size=8, lead=10.5, color="Paper", sa=2),
    "Big Number": dict(fs="Bold", size=18, lead=18, color="PFS Yellow", hyph=False),
    "Stat Number": dict(fs="Bold", size=15, lead=18, color="PFS Navy", align="center", hyph=False),
    "Stat Label": dict(fs="SemiBold", size=6.5, lead=8, color="Caption Grey", caps=True, track=30, align="center", hyph=False),
    "Caption": dict(size=7, lead=9, color="Caption Grey"),
    "Footer": dict(fs="Regular", size=7.5, lead=10, color="Paper", hyph=False),
    "Folio": dict(size=8, lead=10, hyph=False),
    "Folio Right": dict(size=8, lead=10, align="right", hyph=False),
    "Masthead": dict(font="Gibson", fs="Thin", size=62, lead=62, color="PFS Navy", hyph=False, track=-10),
    "Cover Tagline": dict(fs="Medium", size=8, lead=10, color="PFS Navy", hyph=False),
    "Cover Title": dict(fs="Bold", size=34, lead=36, color="Paper", caps=True, hyph=False),
    "Cover Dek": dict(fs="Medium Italic", size=11, lead=14, color="Paper", hyph=False),
    "Cover Tab": dict(fs="Medium", size=10, lead=12, color="Paper", hyph=False),
    "Spread Headline": dict(fs="Bold", size=34, lead=36, color="PFS Navy", hyph=False, track=-10),
    "Spread Headline Light": dict(fs="Light", size=34, lead=36, color="PFS Navy", hyph=False, track=-10),
    "Spread Headline Rev": dict(fs="Bold", size=34, lead=36, color="Paper", hyph=False, track=-10),
    "Spread Headline Light Rev": dict(fs="Light", size=34, lead=36, color="Paper", hyph=False, track=-10),
    "Spread Dek Rev": dict(fs="Light Italic", size=11, lead=14, color="Paper", hyph=False),
    "Big Stat": dict(fs="Bold", size=40, lead=40, color="PFS Navy", hyph=False, track=-20),
    "Big Stat Label": dict(fs="SemiBold", size=7.5, lead=9, color="PFS Navy", caps=True, track=50, hyph=False, sb=2),
    "Time Label": dict(fs="Bold", size=13, lead=15, color="PFS Navy", hyph=False),
    "Panel Body Story": dict(fs="Light", size=9, lead=11.5, color="Paper", sa=4.5),
    "Panel Body Story Drop Cap": dict(fs="Light", size=9, lead=11.5, color="Paper", sa=4.5, drop=2),
    "Yellow Quote": dict(fs="SemiBold Italic", size=13, lead=16.5, color="PFS Navy", hyph=False),
    "Placeholder Label": dict(fs="Medium", size=7, lead=9, color="Caption Grey", align="center", hyph=False),
}
PSTYLES = {k: {**D, **v} for k, v in PSTYLES.items()}
CSTYLES = {  # name: overrides
    "Strong": dict(fs="Bold"),
    "Emph": dict(fs="Light Italic"),
    "End Mark": dict(font="Arial", fs="Regular", color="PFS Navy"),
    "Folio Num": dict(fs="SemiBold", size=10),
    "Folio Dot": dict(fs="Light", size=14, color="PFS Yellow"),
    "Yellow": dict(color="PFS Yellow"),
    "Number": dict(fs="Bold", color="PFS Yellow"),
    "Masthead Bold": dict(font="Gibson", fs="SemiBold"),
}
END = "[[End Mark|●]]"  # navy end-of-article dot

# ---------------------------------------------------------------- spec model
@dataclass
class Box:
    x: float; y: float; w: float; h: float
    fill: str = None; stroke: str = None; sw: float = 0; r: float = 0
    opacity: float = 100; name: str = None; layer: str = "Design"; oval: bool = False; rot: float = 0

@dataclass
class Img(Box):
    label: str = ""
    label_at: tuple = None  # (x, y, w, h) to put the label somewhere other than the frame centre
    def __post_init__(self):
        if self.fill is None: self.fill = "Placeholder Grey"

@dataclass
class Text:
    x: float; y: float; w: float; h: float
    paras: list = field(default_factory=list)  # [(style, text)]
    cols: int = 1; gutter: float = 4.5; inset: float = 0; valign: str = "top"
    name: str = None; layer: str = "Text"; thread: str = None; story: str = None; rot: float = 0

@dataclass
class Page:
    master: str = "A"
    items: list = field(default_factory=list)
    name: str = ""

MASTERS = {}  # key -> dict(name=..., left=[items], right=[items])

def define_masters():
    fl = Text(12, 196, 70, 9, [("Folio", "[[Folio Num|{PAGE}]] [[Folio Dot|•]] pfscotland.org")], valign="bottom", name="Folio")
    fr = Text(66, 196, 70, 9, [("Folio Right", "pfscotland.org [[Folio Dot|•]] [[Folio Num|{PAGE}]]")], valign="bottom", name="Folio")
    MASTERS["A"] = dict(name="Text", left=[fl], right=[fr])
    MASTERS["C"] = dict(name="Cover", left=[], right=[])
define_masters()

# ---------------------------------------------------------------- inline markup
TOK = re.compile(r"\*\*(.+?)\*\*|\[\[([^|\]]+)\|(.+?)\]\]|\*(.+?)\*")
def runs(text):
    """-> list of (charstyle or None, text). ** strong, *emph*, [[Style|text]]."""
    out, pos = [], 0
    for m in TOK.finditer(text):
        if m.start() > pos: out.append((None, text[pos:m.start()]))
        if m.group(1) is not None: out.append(("Strong", m.group(1)))
        elif m.group(2) is not None: out.append((m.group(2), m.group(3)))
        else: out.append(("Emph", m.group(4)))
        pos = m.end()
    if pos < len(text): out.append((None, text[pos:]))
    return out

LOREM = ("lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et "
         "dolore magna aliqua ut enim ad minim veniam quis nostrud exercitation ullamco laboris nisi ut aliquip ex "
         "ea commodo consequat duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat "
         "nulla pariatur excepteur sint occaecat cupidatat non proident sunt in culpa qui officia deserunt mollit anim "
         "id est laborum").split()
def lorem(n, seed=0):
    w = [LOREM[(i * 7 + seed * 13) % len(LOREM)] for i in range(n)]
    s, out = 0, []
    for i, word in enumerate(w):
        if s == 0: word = word.capitalize()
        out.append(word); s += 1
        if s > 9 and (i * 3 + seed) % 5 == 0: out[-1] += "."; s = 0
    return " ".join(out).rstrip(".,") + "."

def spread_groups(n):
    """[[0], [1, 2], [3, 4], ..., [n-1]] - cover alone, facing pairs, back cover alone."""
    groups = [[0]] + [[i, i + 1] for i in range(1, n - 1, 2)]
    if groups[-1][-1] != n - 1: groups.append([n - 1])
    return groups

# ================================================================= IDML
def xa(s):
    return html.escape(str(s), quote=True)

class IDML:
    def __init__(self, pages, doc_name):
        self.pages, self.doc_name = pages, doc_name
        self.n = 0; self.stories = []; self.layers = {"Design": "uL1", "Text": "uL2", "Placeholder Labels": "uL3"}
        self.threads = {}  # thread id -> list of frame ids (in order)

    def uid(self, p="u"):
        self.n += 1; return f"{p}{self.n:x}"

    # geometry -------------------------------------------------------
    @staticmethod
    def spread_xy(side):  # page origin (trim top-left) in spread coords, pt
        return (-PW * PT if side == "L" else 0.0), -PH * PT / 2

    def path(self, x0, y0, w, h, oval=False):
        pts = []
        if oval:
            k = 0.5523
            cx, cy, rx, ry = x0 + w / 2, y0 + h / 2, w / 2, h / 2
            for ax, ay, lx, ly, rx_, ry_ in [
                (cx, y0, cx - k * rx, y0, cx + k * rx, y0),
                (x0 + w, cy, x0 + w, cy - k * ry, x0 + w, cy + k * ry),
                (cx, y0 + h, cx + k * rx, y0 + h, cx - k * rx, y0 + h),
                (x0, cy, x0, cy + k * ry, x0, cy - k * ry)]:
                pts.append(f'<PathPointType Anchor="{ax:.3f} {ay:.3f}" LeftDirection="{lx:.3f} {ly:.3f}" RightDirection="{rx_:.3f} {ry_:.3f}"/>')
        else:
            for ax, ay in [(x0, y0), (x0, y0 + h), (x0 + w, y0 + h), (x0 + w, y0)]:
                pts.append(f'<PathPointType Anchor="{ax:.3f} {ay:.3f}" LeftDirection="{ax:.3f} {ay:.3f}" RightDirection="{ax:.3f} {ay:.3f}"/>')
        return ('<Properties><PathGeometry><GeometryPathType PathOpen="false"><PathPointArray>'
                + "".join(pts) + "</PathPointArray></GeometryPathType></PathGeometry></Properties>")

    def place(self, it, side):
        """local path (centred on item) + ItemTransform (rotation + translation)."""
        ox, oy = self.spread_xy(side)
        w, h = it.w * PT, it.h * PT
        cx, cy = ox + (it.x + it.w / 2) * PT, oy + (it.y + it.h / 2) * PT
        t = math.radians(it.rot)
        c, s = math.cos(t), math.sin(t)
        return self.path(-w / 2, -h / 2, w, h, getattr(it, "oval", False)), f"{c:.6f} {s:.6f} {-s:.6f} {c:.6f} {cx:.3f} {cy:.3f}"

    # items ----------------------------------------------------------
    def corner(self, r):
        if not r: return ""
        rr = r * PT
        return "".join(f' {c}CornerOption="RoundedCorner" {c}CornerRadius="{rr:.3f}"' for c in ("TopLeft", "TopRight", "BottomLeft", "BottomRight"))

    def box_xml(self, it, side):
        geo, tf = self.place(it, side)
        tag = "Oval" if it.oval else "Rectangle"
        ctype = "GraphicType" if isinstance(it, Img) else "Unassigned"
        name = it.name or (f"IMG – {it.label}" if isinstance(it, Img) else "")
        stroke = f' StrokeColor="{col_ref(it.stroke)}" StrokeWeight="{it.sw}"' if it.stroke else ' StrokeColor="Swatch/None" StrokeWeight="0"'
        trans = (f'<TransparencySetting><BlendingSetting BlendMode="Normal" Opacity="{it.opacity}"/></TransparencySetting>'
                 if it.opacity < 100 else "")
        xml = (f'<{tag} Self="{self.uid()}" Name="{xa(name)}" ItemLayer="{self.layers[it.layer]}" ContentType="{ctype}" '
               f'FillColor="{col_ref(it.fill)}"{stroke}{"" if it.oval else self.corner(it.r)} ItemTransform="{tf}">'
               f'{geo}{trans}</{tag}>')
        if isinstance(it, Img) and it.label:
            lx, ly, lw, lh = it.label_at or (it.x + 2, it.y + 2, max(it.w - 4, 4), max(it.h - 4, 4))
            lab = Text(lx, ly, lw, lh, [("Placeholder Label", it.label)],
                       valign="center", layer="Placeholder Labels", name="Label – delete when photo placed", rot=it.rot)
            xml += self.text_xml(lab, side)
        return xml

    def text_xml(self, it, side):
        fid = self.uid("tf")
        if it.thread:
            chain = self.threads.setdefault(it.thread, {"frames": [], "story": None, "paras": []})
            if chain["story"] is None:
                chain["story"] = self.uid("st"); self.stories.append((chain["story"], chain["paras"]))
            chain["paras"].extend(it.paras); chain["frames"].append(fid); sid = chain["story"]
        else:
            sid = self.uid("st"); self.stories.append((sid, it.paras))
        geo, tf = self.place(it, side)
        ins = it.inset * PT
        vj = {"top": "TopAlign", "center": "CenterAlign", "bottom": "BottomAlign"}[it.valign]
        return (f'<TextFrame Self="{fid}" Name="{xa(it.name or "")}" ParentStory="{sid}" PreviousTextFrame="@PREV_{fid}" NextTextFrame="@NEXT_{fid}" '
                f'ContentType="TextType" ItemLayer="{self.layers[it.layer]}" FillColor="Swatch/None" StrokeColor="Swatch/None" StrokeWeight="0" ItemTransform="{tf}">'
                f'{geo}<TextFramePreference TextColumnCount="{it.cols}" TextColumnGutter="{it.gutter * PT:.3f}" VerticalJustification="{vj}">'
                f'<Properties><InsetSpacing type="list">' + f'<ListItem type="unit">{ins:.3f}</ListItem>' * 4 +
                '</InsetSpacing></Properties></TextFramePreference></TextFrame>')

    def items_xml(self, items, side):
        out = []
        for it in items:
            out.append(self.text_xml(it, side) if isinstance(it, Text) else self.box_xml(it, side))
        return "".join(out)

    # stories --------------------------------------------------------
    def story_xml(self, sid, paras):
        body = []
        for i, (ps, text) in enumerate(paras):
            csr = []
            for cs, t in runs(text):
                csref = f"CharacterStyle/{cs}" if cs else "CharacterStyle/$ID/[No character style]"
                parts = re.split(r"(\{PAGE\}|\n)", t)
                content = ""
                for p in parts:
                    if p == "{PAGE}": content += "<Content><?ACE 18?></Content>"
                    elif p == "\n": content += "<Content>\u2028</Content>"
                    elif p: content += f"<Content>{html.escape(p, quote=False)}</Content>"
                csr.append(f'<CharacterStyleRange AppliedCharacterStyle="{xa(csref)}">{content}</CharacterStyleRange>')
            br = '<CharacterStyleRange AppliedCharacterStyle="CharacterStyle/$ID/[No character style]"><Br/></CharacterStyleRange>' if i < len(paras) - 1 else ""
            body.append(f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/{xa(ps)}">{"".join(csr)}{br}</ParagraphStyleRange>')
        return self.wrap("Story", f'<Story Self="{sid}" AppliedTOCStyle="n" TrackChanges="false" StoryTitle="$ID/" AppliedNamedGrid="n">'
                         '<StoryPreference OpticalMarginAlignment="false" OpticalMarginSize="12" FrameType="TextFrameType" StoryOrientation="Horizontal" StoryDirection="LeftToRightDirection"/>'
                         + "".join(body) + "</Story>")

    # resources ------------------------------------------------------
    @staticmethod
    def wrap(kind, inner):
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                f'<idPkg:{kind} xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="16.0">{inner}</idPkg:{kind}>')

    def graphic(self):
        c = ['<Color Self="Color/Black" Model="Process" Space="CMYK" ColorValue="0 0 0 100" ColorOverride="Specialblack" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="Black" ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/>',
             '<Color Self="Color/Paper" Model="Process" Space="CMYK" ColorValue="0 0 0 0" ColorOverride="Specialpaper" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="Paper" ColorEditable="true" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/>',
             '<Color Self="Color/Registration" Model="Registration" Space="CMYK" ColorValue="100 100 100 100" ColorOverride="Specialregistration" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="Registration" ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/>']
        for name, (cmyk, _) in SWATCHES.items():
            c.append(f'<Color Self="Color/{xa(name)}" Model="Process" Space="CMYK" ColorValue="{" ".join(str(v) for v in cmyk)}" ColorOverride="Normal" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="{xa(name)}" ColorEditable="true" ColorRemovable="true" Visible="true" SwatchCreatorID="7937"/>')
        inks = "".join(f'<Ink Self="Ink/$ID/Process {n}" Name="$ID/Process {n}" Angle="{a}" ConvertToProcess="false" Frequency="70" NeutralDensity="{d}" PrintInk="true" TrapOrder="{o}" InkType="Normal"/>'
                       for o, (n, a, d) in enumerate([("Cyan", 75, 0.61), ("Magenta", 15, 0.76), ("Yellow", 0, 0.16), ("Black", 45, 1.7)], 1))
        return self.wrap("Graphic", inks + "".join(c) + '<Swatch Self="Swatch/None" Name="None" ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/>'
                         '<StrokeStyle Self="StrokeStyle/$ID/Solid" Name="$ID/Solid"/>')

    def fonts(self):
        fam = {}
        for s in list(PSTYLES.values()) + list(CSTYLES.values()):
            if "font" in s: fam.setdefault(s["font"], set()).add(s.get("fs", "Regular"))
        fam.setdefault("Poppins", set()).update(["Light", "Light Italic", "Regular", "Italic", "Medium", "Medium Italic", "SemiBold", "SemiBold Italic", "Bold"])
        out = []
        for f, styles in fam.items():
            fonts = "".join(f'<Font Self="di{abs(hash(f + st)) % 10**8:x}" FontFamily="{xa(f)}" Name="{xa(f + " " + st)}" PostScriptName="{xa((f + "-" + st).replace(" ", ""))}" Status="Installed" FontStyleName="{xa(st)}" FontType="OpenTypeTT" WritingScript="0" FullName="{xa(f + " " + st)}" FullNameNative="{xa(f + " " + st)}" FontStyleNameNative="{xa(st)}" PlatformName="$ID/" Version=""/>' for st in sorted(styles))
            out.append(f'<FontFamily Self="di{abs(hash(f)) % 10**8:x}" Name="{xa(f)}">{fonts}</FontFamily>')
        return self.wrap("Fonts", "".join(out))

    @staticmethod
    def style_attrs(s, full):
        a = []
        if full or "size" in s: a.append(f'PointSize="{s["size"]}"')
        if full or "fs" in s: a.append(f'FontStyle="{xa(s["fs"])}"')
        if full or "color" in s: a.append(f'FillColor="{col_ref(s["color"])}"')
        if full:
            a.append(f'Justification="{ {"left": "LeftAlign", "center": "CenterAlign", "right": "RightAlign", "justify": "LeftJustified"}[s["align"]]}"')
            a += [f'SpaceBefore="{s["sb"]}"', f'SpaceAfter="{s["sa"]}"', f'Hyphenation="{str(s["hyph"]).lower()}"',
                  f'Capitalization="{"AllCaps" if s["caps"] else "Normal"}"', f'Tracking="{s["track"]}"',
                  f'DropCapLines="{s["drop"]}"', f'DropCapCharacters="{1 if s["drop"] else 0}"',
                  f'LeftIndent="{s["li"]}"', f'FirstLineIndent="{s["fi"]}"']
        props = []
        if full or "font" in s: props.append(f'<AppliedFont type="string">{xa(s["font"])}</AppliedFont>')
        if full: props.append(f'<Leading type="unit">{s["lead"]}</Leading>')
        return " ".join(a), "".join(props)

    def styles(self):
        cs = ['<CharacterStyle Self="CharacterStyle/$ID/[No character style]" Imported="false" Name="$ID/[No character style]"/>']
        for name, s in CSTYLES.items():
            a, p = self.style_attrs(s, False)
            cs.append(f'<CharacterStyle Self="CharacterStyle/{xa(name)}" Name="{xa(name)}" {a}><Properties><BasedOn type="string">$ID/[No character style]</BasedOn>{p}</Properties></CharacterStyle>')
        a, p = self.style_attrs(D, True)
        ps = [f'<ParagraphStyle Self="ParagraphStyle/$ID/[No paragraph style]" Name="$ID/[No paragraph style]" Imported="false" {a}><Properties>{p}</Properties></ParagraphStyle>',
              '<ParagraphStyle Self="ParagraphStyle/$ID/NormalParagraphStyle" Name="$ID/NormalParagraphStyle" Imported="false"><Properties><BasedOn type="string">$ID/[No paragraph style]</BasedOn></Properties></ParagraphStyle>']
        for name, s in PSTYLES.items():
            a, p = self.style_attrs(s, True)
            ps.append(f'<ParagraphStyle Self="ParagraphStyle/{xa(name)}" Name="{xa(name)}" Imported="false" NextStyle="ParagraphStyle/{xa(name)}" {a}><Properties><BasedOn type="string">$ID/[No paragraph style]</BasedOn>{p}</Properties></ParagraphStyle>')
        return self.wrap("Styles", f'<RootCharacterStyleGroup Self="u79">{"".join(cs)}</RootCharacterStyleGroup>'
                         f'<RootParagraphStyleGroup Self="u78">{"".join(ps)}</RootParagraphStyleGroup>'
                         '<RootObjectStyleGroup Self="u7a"><ObjectStyle Self="ObjectStyle/$ID/[None]" Name="$ID/[None]"/>'
                         '<ObjectStyle Self="ObjectStyle/$ID/[Normal Graphics Frame]" Name="$ID/[Normal Graphics Frame]"/>'
                         '<ObjectStyle Self="ObjectStyle/$ID/[Normal Text Frame]" Name="$ID/[Normal Text Frame]"/></RootObjectStyleGroup>')

    def margin(self):
        return f'<MarginPreference ColumnCount="2" ColumnGutter="{4.5 * PT:.3f}" Top="{12 * PT:.3f}" Bottom="{15 * PT:.3f}" Left="{12 * PT:.3f}" Right="{12 * PT:.3f}" ColumnDirection="Horizontal" ColumnsPositions="0 {59.75 * PT:.3f} {64.25 * PT:.3f} {124 * PT:.3f}"/>'

    def preferences(self):
        b = BLEED * PT
        return self.wrap("Preferences",
            f'<DocumentPreference PageHeight="{PH * PT:.4f}" PageWidth="{PW * PT:.4f}" PagesPerDocument="{len(self.pages)}" FacingPages="true" '
            f'DocumentBleedTopOffset="{b:.4f}" DocumentBleedBottomOffset="{b:.4f}" DocumentBleedInsideOrLeftOffset="{b:.4f}" DocumentBleedOutsideOrRightOffset="{b:.4f}" '
            'DocumentBleedUniformSize="true" SlugTopOffset="0" SlugBottomOffset="0" SlugInsideOrLeftOffset="0" SlugRightOrOutsideOffset="0" '
            'PageBinding="LeftToRight" ColumnDirection="Horizontal" Intent="PrintIntent" AllowPageShuffle="true" PreserveLayoutWhenShuffling="true" StartPageNumber="1"/>'
            + self.margin() +
            f'<GridPreference BaselineStart="{12 * PT:.3f}" BaselineDivision="10.75" BaselineShown="false" BaselineGridRelativeOption="TopOfMarginOfPage"/>'
            '<ViewPreference HorizontalMeasurementUnits="Millimeters" VerticalMeasurementUnits="Millimeters" TypographicMeasurementUnits="Points" TextSizeMeasurementUnits="Points"/>')

    def page_xml(self, pid, name, side, master_ref):
        ox, oy = self.spread_xy(side)
        return (f'<Page Self="{pid}" Name="{name}" AppliedMaster="{master_ref}" OverrideList="" TabOrder="" '
                f'GeometricBounds="0 0 {PH * PT:.4f} {PW * PT:.4f}" ItemTransform="1 0 0 1 {ox:.4f} {oy:.4f}" MasterPageTransform="1 0 0 1 0 0">'
                + self.margin() + '</Page>')

    # build ----------------------------------------------------------
    def build(self, path):
        files = {}
        master_ids = {}
        msp = []
        for key, m in MASTERS.items():
            mid = "m" + key; master_ids[key] = mid
            inner = (f'<MasterSpread Self="{mid}" Name="{key}-{m["name"]}" NamePrefix="{key}" BaseName="{m["name"]}" ShowMasterItems="true" PageCount="2" OverriddenPageItemProps="" PrimaryTextFrame="n" ItemTransform="1 0 0 1 0 0">'
                     + self.page_xml(self.uid("mp"), key, "L", "n") + self.page_xml(self.uid("mp"), key, "R", "n")
                     + self.items_xml(m["left"], "L") + self.items_xml(m["right"], "R") + "</MasterSpread>")
            files[f"MasterSpreads/MasterSpread_{mid}.xml"] = self.wrap("MasterSpread", inner)
            msp.append(mid)
        # spreads: [1], [2,3], ... , [12]
        groups = spread_groups(len(self.pages))
        spreads, first_page = [], None
        for g in groups:
            sid = self.uid("sp"); body = []
            for i in g:
                side = "R" if (i % 2 == 0) else "L"
                pid = self.uid("pg"); first_page = first_page or pid
                pg = self.pages[i]
                body.append(self.page_xml(pid, str(i + 1), side, master_ids[pg.master]))
            for i in g:
                side = "R" if (i % 2 == 0) else "L"
                body.append(self.items_xml(self.pages[i].items, side))
            inner = (f'<Spread Self="{sid}" PageCount="{len(g)}" BindingLocation="{0 if g == [0] else 1}" AllowPageShuffle="true" ShowMasterItems="true" ItemTransform="1 0 0 1 0 0" FlattenerOverride="Default">'
                     + "".join(body) + "</Spread>")
            files[f"Spreads/Spread_{sid}.xml"] = self.wrap("Spread", inner); spreads.append(sid)
        # thread links
        nxt, prv = {}, {}
        for ch in self.threads.values():
            f = ch["frames"]
            for a, b in zip(f, f[1:]): nxt[a] = b; prv[b] = a
        def fix(xml):
            xml = re.sub(r'@PREV_(\w+)', lambda m: prv.get(m.group(1), "n"), xml)
            return re.sub(r'@NEXT_(\w+)', lambda m: nxt.get(m.group(1), "n"), xml)
        files = {k: fix(v) for k, v in files.items()}
        for sid, paras in self.stories:
            files[f"Stories/Story_{sid}.xml"] = self.story_xml(sid, paras)
        files["Resources/Graphic.xml"] = self.graphic()
        files["Resources/Fonts.xml"] = self.fonts()
        files["Resources/Styles.xml"] = self.styles()
        files["Resources/Preferences.xml"] = self.preferences()
        files["XML/Tags.xml"] = self.wrap("Tags", '<XMLTag Self="XMLTag/Root" Name="Root"><Properties><TagColor type="enumeration">LightBlue</TagColor></Properties></XMLTag>')
        files["XML/BackingStory.xml"] = self.wrap("BackingStory", '<XmlStory Self="ubs" AppliedTOCStyle="n" TrackChanges="false" StoryTitle="$ID/" AppliedNamedGrid="n"><ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/$ID/NormalParagraphStyle"><CharacterStyleRange AppliedCharacterStyle="CharacterStyle/$ID/[No character style]"/></ParagraphStyleRange></XmlStory>')
        layers = "".join(f'<Layer Self="{lid}" Name="{xa(n)}" Visible="true" Locked="false" IgnoreWrap="false" ShowGuides="true" LockGuides="false" UI="true" Expendable="true" Printable="{"false" if n == "Placeholder Labels" else "true"}"><Properties><LayerColor type="enumeration">{c}</LayerColor></Properties></Layer>'
                         for (n, lid), c in zip(self.layers.items(), ["LightBlue", "Red", "Green"]))
        story_ids = [s for s, _ in self.stories]
        dm = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<?aid style="50" type="document" readerVersion="6.0" featureSet="257" product="16.0(32)" ?>\n'
              f'<Document xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="16.0" Self="d" StoryList="ubs {" ".join(story_ids)}" Name="{xa(self.doc_name)}.indd" ZeroPoint="0 0" ActiveLayer="uL2" CMYKProfile="U.S. Web Coated (SWOP) v2" RGBProfile="sRGB IEC61966-2.1" SolidColorIntent="UseColorSettings" AfterBlendingIntent="UseColorSettings" DefaultImageIntent="UseColorSettings" RGBPolicy="PreserveEmbeddedProfiles" CMYKPolicy="CombinationOfPreserveAndSafeCmyk" AccurateLABSpots="false">'
              '<Language Self="Language/$ID/English%3a UK" Name="$ID/English: UK" SingleQuotes="‘’" DoubleQuotes="“”" PrimaryLanguageName="$ID/English" SublanguageName="$ID/UK" Id="270" HyphenationVendor="Hunspell" SpellingVendor="Hunspell"/>'
              '<idPkg:Graphic src="Resources/Graphic.xml"/><idPkg:Fonts src="Resources/Fonts.xml"/><idPkg:Styles src="Resources/Styles.xml"/>'
              '<idPkg:Preferences src="Resources/Preferences.xml"/><idPkg:Tags src="XML/Tags.xml"/>' + layers
              + "".join(f'<idPkg:MasterSpread src="MasterSpreads/MasterSpread_{m}.xml"/>' for m in msp)
              + "".join(f'<idPkg:Spread src="Spreads/Spread_{s}.xml"/>' for s in spreads)
              + f'<Section Self="uSec" Length="{len(self.pages)}" Name="" ContinueNumbering="true" IncludeSectionPrefix="false" PageNumberStyle="Arabic" PageStart="{first_page}" SectionPrefix="" Marker=""/>'
              '<idPkg:BackingStory src="XML/BackingStory.xml"/>'
              + "".join(f'<idPkg:Story src="Stories/Story_{s}.xml"/>' for s in story_ids) + "</Document>")
        files["designmap.xml"] = dm
        files["META-INF/container.xml"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                                           '<rootfiles><rootfile full-path="designmap.xml" media-type="text/xml"/></rootfiles></container>')
        with zipfile.ZipFile(path, "w") as z:
            z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.adobe.indesign-idml-package", compress_type=zipfile.ZIP_STORED)
            for k, v in files.items():
                z.writestr(k, v.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        return files

# ================================================================= HTML preview
WEIGHT = {"Thin": 200, "ExtraLight": 200, "Light": 300, "Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700, "Black": 900}
def css_font(s):
    fs = s.get("fs", "Regular"); italic = "Italic" in fs
    w = WEIGHT.get(fs.replace("Italic", "").strip() or "Regular", 400)
    fam = {"Gibson": "Gibson,Poppins,sans-serif", "Arial": "Arial,sans-serif"}.get(s.get("font", "Poppins"), "Poppins,sans-serif")
    return f"font-family:{fam};font-weight:{w};font-style:{'italic' if italic else 'normal'};"

def cls_(n): return re.sub(r"\W", "_", n)

def html_preview(pages):
    css = ["@page{size:148mm 210mm;margin:0}@page spread{size:296mm 210mm;margin:0}*{box-sizing:border-box;margin:0;padding:0}body{background:#888}",
           ".pg{position:relative;width:148mm;height:210mm;overflow:hidden;background:#fff;page-break-after:always}.pg.spread{width:296mm;page:spread}",
           ".tf p.cont::first-letter{float:none;font-size:inherit;line-height:inherit;margin:0}.it{position:absolute}.tf{overflow:hidden;column-fill:auto}.tf p{orphans:1;widows:1}.lab{display:flex;align-items:center;justify-content:center}"]
    for n, s in PSTYLES.items():
        cls = "p-" + cls_(n)
        css.append(f".{cls}{{{css_font(s)}font-size:{s['size']}pt;line-height:{s['lead']}pt;color:{HEX[s['color']]};text-align:{s['align']};"
                   f"margin-top:{s['sb']}pt;margin-bottom:{s['sa']}pt;letter-spacing:{s['track'] / 1000}em;{'text-transform:uppercase;' if s['caps'] else ''}"
                   f"{'hyphens:auto;' if s['hyph'] else ''}padding-left:{s['li']}pt;text-indent:{s['fi']}pt}}")
        if s["drop"]:
            css.append(f".{cls}::first-letter{{float:left;font-size:{s['lead'] * s['drop'] * 1.05}pt;line-height:{s['lead'] * s['drop']}pt;margin:0.6pt 1.5pt 0 0}}")
    for n, s in CSTYLES.items():
        css.append(f".c-{cls_(n)}{{{css_font({**D, **s}) if ('fs' in s or 'font' in s) else ''}"
                   f"{'font-size:%spt;' % s['size'] if 'size' in s else ''}{'color:%s;' % HEX[s['color']] if 'color' in s else ''}}}")
    out = [f"<!doctype html><html lang='en-GB'><head><meta charset='utf-8'><style>{''.join(css)}</style></head><body>"]
    for g in spread_groups(len(pages)):
        out.append(f"<div class='pg{' spread' if len(g) == 2 else ''}' data-page='{'-'.join(str(i + 1) for i in g)}'>")
        items = []
        for j, i in enumerate(g):
            pg, side, off = pages[i], ("R" if i % 2 == 0 else "L"), 148.0 * j
            its = list(pg.items) + (MASTERS[pg.master]["right" if side == "R" else "left"] if pg.master in MASTERS else [])
            for it in its:
                it2 = replace(it, x=it.x + off)
                if isinstance(it, Img) and it.label_at:
                    lx, ly, lw, lh = it.label_at; it2 = replace(it2, label_at=(lx + off, ly, lw, lh))
                items.append((i, it2))
        if len(g) == 2:
            items.append((g[0], Box(148, -1, 0.01, 212, stroke="Caption Grey", sw=0.3, name="spine guide (preview only)")))
        for i, it in items:
            st = f"left:{it.x}mm;top:{it.y}mm;width:{it.w}mm;height:{it.h}mm;" + (f"transform:rotate({it.rot}deg);" if it.rot else "")
            if isinstance(it, Text):
                pad = f"padding:{it.inset}mm;"
                cols = f"column-count:{it.cols};column-gap:{it.gutter}mm;" if it.cols > 1 else ""
                va = {"top": "", "center": "display:flex;flex-direction:column;justify-content:center;", "bottom": "display:flex;flex-direction:column;justify-content:flex-end;"}[it.valign]
                paras = []
                for ps, text in it.paras:
                    t = "".join(f"<span class='c-{cls_(cs)}'>{html.escape(x)}</span>" if cs else html.escape(x) for cs, x in runs(text.replace("{PAGE}", str(i + 1))))
                    paras.append(f"<p class='p-{cls_(ps)}'>{t.replace(chr(10), '<br>')}</p>")
                inner = "".join(paras)
                if it.cols == 1 and it.valign != "top": inner = f"<div>{inner}</div>"
                thr = f" data-thread='{it.thread}'" if it.thread else ""
                out.append(f"<div class='it tf'{thr} data-name='{html.escape((it.name or '') + ' p' + str(i + 1))}' style='{st}{pad}{cols}{va}'>{inner}</div>")
            else:
                bg = HEX.get(it.fill, "transparent")
                bd = f"border:{it.sw}pt solid {HEX[it.stroke]};" if it.stroke else ""
                rad = "border-radius:50%;" if it.oval else (f"border-radius:{it.r}mm;" if it.r else "")
                op = f"opacity:{it.opacity / 100};" if it.opacity < 100 else ""
                lab = ""
                if isinstance(it, Img) and it.label:
                    lpos = ""
                    if it.label_at:
                        lx, ly, lw, lh = it.label_at
                        lpos = f"position:absolute;left:{lx - it.x}mm;top:{ly - it.y}mm;width:{lw}mm;height:{lh}mm;"
                    lab = (f"<div class='lab' style='{lpos or 'width:100%;height:100%;'}padding:2mm;{css_font(PSTYLES['Placeholder Label'])}font-size:7pt;line-height:9pt;"
                           f"color:#6D6E71;text-align:center;background:repeating-linear-gradient(45deg,transparent 0 6px,rgba(0,0,0,.04) 6px 12px)'>{html.escape(it.label)}</div>")
                out.append(f"<div class='it' style='{st}background:{bg};{bd}{rad}{op}'>{lab}</div>")
        out.append("</div>")
    out.append("</body></html>")
    return "".join(out)

THREAD_JS = """() => {
  const over = e => e.scrollHeight > e.clientHeight + 1;
  const th = {}; document.querySelectorAll('.tf[data-thread]').forEach(e => (th[e.dataset.thread] ??= []).push(e));
  for (const fr of Object.values(th)) for (let i = 0; i < fr.length - 1; i++) {
    const a = fr[i], b = fr[i + 1];
    while (over(a) && a.children.length) b.prepend(a.lastElementChild);
    const p = b.firstElementChild; if (!p) continue;
    const words = p.innerHTML.split(' '); const q = p.cloneNode(); q.innerHTML = ''; a.append(q);
    let k = 0; while (k < words.length) { q.innerHTML = words.slice(0, k + 1).join(' '); if (over(a)) { q.innerHTML = words.slice(0, k).join(' '); break; } k++; }
    if (k === 0) q.remove(); else if (k >= words.length) p.remove(); else { p.innerHTML = words.slice(k).join(' '); p.classList.add('cont'); }
  }
}"""

CHECK_JS = """() => [...document.querySelectorAll('.tf')].filter(e => {
  const inner = e.firstElementChild && e.firstElementChild.tagName==='DIV' ? e.firstElementChild : e;
  if (getComputedStyle(e).columnCount !== 'auto' && e.scrollWidth > e.clientWidth + 4) return true;
  return e.scrollHeight > e.clientHeight + 4 || inner.scrollHeight > e.clientHeight + 4;
}).map(e => e.dataset.name).filter(n => !n.startsWith('Quote mark'))"""

def render(html_path, pdf_path, png_dir):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 900})
        pg.goto("file://" + os.path.abspath(html_path)); pg.wait_for_timeout(300)
        pg.evaluate(THREAD_JS)
        over = pg.evaluate(CHECK_JS)
        pg.pdf(path=pdf_path, print_background=True, prefer_css_page_size=True)
        os.makedirs(png_dir, exist_ok=True)
        for i, el in enumerate(pg.query_selector_all(".pg"), 1):
            el.screenshot(path=os.path.join(png_dir, f"sheet-{i:02d}_p{el.get_attribute('data-page')}.png"))
        b.close()
    return over

def load_spec(path):
    spec = importlib.util.spec_from_file_location("spec", path); m = importlib.util.module_from_spec(spec)
    sys.modules["pfs_mockup"] = sys.modules[__name__]; spec.loader.exec_module(m); return m

if __name__ == "__main__":
    spec = load_spec(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    name = spec.DOC_NAME
    IDML(spec.PAGES, name).build(os.path.join(out, name + ".idml"))
    hp = os.path.join(out, name + "_preview.html")
    open(hp, "w").write(html_preview(spec.PAGES))
    over = render(hp, os.path.join(out, name + "_preview.pdf"), os.path.join(out, "png"))
    print("IDML + preview written to", out)
    print("Overset frames:", over or "none")
