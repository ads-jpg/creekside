"""Snackify December 2026 emails, styled to match www.snackify.co.

Design system taken from the live site (theme settings + homepage):
  font      Instrument Sans (headings + body)
  green     #008059  text, headings, header bar
  lime      #AFDC36  announcement bar + primary pill buttons (white text)
  footer    #222222  with the white/lime footer logo
  tiles     flat product-photo colors: red #FF003C, mint #76D5A9, teal #4CD0B9,
            plus the lifestyle colors #FCC103 #FF8075 #19AC80 #33D794
Products, prices and images come from the store's products.json (Dec 2026).
"""
from pathlib import Path

OUT = Path(__file__).parent
FONT = "'Instrument Sans','Helvetica Neue',Helvetica,Arial,sans-serif"
HFONT = "'Rokkitt',Rockwell,'Roboto Slab','Courier New',Georgia,serif"  # header font (Snackify brand font)
GREEN, LIME, DARK, TEXT = "#008059", "#AFDC36", "#222222", "#3A3A3A"
SITE = "https://www.snackify.co"
CDN = "https://cdn.shopify.com/s/files/1/2616/9618/files/"


HV = "&v=1762275332"  # Holiday_2.png version


def cdn(name, w=1200):
    return f"{CDN}{name}?width={w}"


LOGO_WHITE = cdn("Snackify_logo_white_750x.png", 600)
FOOTER_LOGO = cdn("footer_logo.png", 400)

P = {  # handle: (title, price, image, url)
    "holiday": ("Holiday Celebration Box", 32.99, cdn("Holiday_2.png", 800) + HV, f"{SITE}/products/celebration-box"),
    "family": ("Family Care Package", 29.99, cdn("FamilyBox.png", 800), f"{SITE}/products/family-care-package"),
    "office": ("Office Snacks Box", 36.99, cdn("OfficeBox_3.png", 600), f"{SITE}/products/office-snacks-box"),
    "wellness": ("Wellness Box", 39.99, cdn("WellnessBox.png", 600), f"{SITE}/products/wellness-box"),
    "gfv": ("Gluten Free and Vegan Box", 34.99, cdn("GlutenFreeVegan.png", 600), f"{SITE}/products/gluten-free-and-vegan-box"),
    "bars": ("Hormbles Chormbles Protein Candy Bars", 3.50, cdn("Hormbles_bar_Product.png", 600), f"{SITE}/products/hormble-chormbles-protein-candy-bars"),
    "minis": ("Hormbles Chormbles Protein Candy Minis", 7.29, cdn("1_a19f8fd7-3260-4a11-8624-0d38125c4ea8.png", 600), f"{SITE}/products/hormbles-chormbles-protein-candy-minis"),
    "powercrunch": ("Power Crunch Triple Chocolate Protein Bar", 3.65, cdn("1_81bec801-4d99-46e5-9196-d57db8a2fc00.png", 600), f"{SITE}/products/powercrunch"),
    "iqbar": ("IQBAR Protein Bar Variety", 3.25, cdn("1_488464fc-165f-4cbe-9993-03230a01da09.png", 600), f"{SITE}/collections/candy-sweets/products/iqbar"),
    # bulk collection
    "bulk_minis": ("Milk Chocolate Minis (6 bags)", 49.99, cdn("hc-pdp-sup-milk-choc-newname-01.jpg", 600), f"{SITE}/products/milk-chocolate-minis"),
    "bulk_mammoth": ("Mammoth Bar Variety Box 10 Pack", 31.95, cdn("MammothBar-4-26-19-1155-Edit-2.jpg", 600), f"{SITE}/products/variety-box-10-pack"),
    "bulk_fudge": ("Salted Fudge Protein Candy Bars", 39.99, cdn("hormbles-chormbles-salted-fudge-2400.jpg", 600), f"{SITE}/products/salted-fudge"),
    "bulk_skout": ("Skout Oatmeal Chocolate Chip Cookies", 21.99, cdn("SkoutOrganic_eComm_SoftBakedCookies_OatmealChocolateChip_10CookiePack_Hero.png", 600), f"{SITE}/products/skout-organic-oatmeal-chocolate-chip-soft-baked-cookies"),
}
FLAVORS = [
    ("Milk Chocolate", f"{SITE}/products/milk-chocolate", cdn("hormbles-chormbles-milk-chocolate-2400.jpg", 400)),
    ("Salted Fudge", f"{SITE}/products/salted-fudge", cdn("hormbles-chormbles-salted-fudge-2400.jpg", 400)),
    ("Peanut Butter", f"{SITE}/products/peanut-butter", cdn("hormbles-chormbles-peanut-butter-2400.jpg", 400)),
    ("Peanut Caramel Nougat", f"{SITE}/products/peanut-caramel-nougat-minis", cdn("hc-pdp-sup-peanut-caramel-nougat-EDITED.jpg", 400)),
]
BULK_URL = f"{SITE}/collections/bulk-snacks"
BOXES_URL = f"{SITE}/collections/snack-boxes"
HORMBLES_URL = P["bars"][3]
HB_CROP = 17  # % of width trimmed from the banner's blank top

TILE_H = 160  # equal-height tiles
T = 'cellpadding="0" cellspacing="0" border="0" role="presentation"'


def money(x):
    return f"${x:,.2f}"


def off10(x):
    return money(round(x * 0.9 - 1e-9, 2))


# ---------- building blocks ----------

def tr(inner, bg="#FFFFFF", pad="0", align="center", cls="px"):
    return f'<tr><td align="{align}" class="{cls}" style="background:{bg};padding:{pad};">{inner}</td></tr>'


SCALE = 1.12  # body text runs a little larger than the site's defaults


def nb(s):
    """Glue the last two words together so no line ends on a single orphaned word."""
    head, sep, tail = s.rpartition(" ")
    return f"{head}&nbsp;{tail}" if sep and "{" not in s and "<" not in tail and ">" not in tail else s


def text(s, size=16, color=TEXT, weight=400, align="center", mb=0, lh=None, extra="", scale=True, glue=True):
    lh = lh or round(size * 1.5)
    if scale and size < 30:
        size, lh = round(size * SCALE), round(lh * SCALE)
    if glue:
        s = nb(s)
    return (f'<p style="margin:0 0 {mb}px;font-family:{FONT};font-size:{size}px;line-height:{lh}px;'
            f'font-weight:{weight};color:{color};text-align:{align};{extra}">{s}</p>')


def heading(s, size=34, color=GREEN, align="center", mb=10, cls="h2"):
    size = round(size * 1.08)
    s = nb(s)
    return (f'<h2 class="{cls}" style="margin:0 0 {mb}px;font-family:{HFONT};font-size:{size}px;line-height:{round(size*1.08)}px;'
            f'font-weight:700;letter-spacing:0;color:{color};text-align:{align};text-wrap:balance;">{s}</h2>')


def button(label, href, bg=LIME, fg="#FFFFFF", align="center", size=16, pad="16px 36px"):
    return (f'<table align="{align}" {T} style="border-collapse:separate;"><tr><td align="center" bgcolor="{bg}" style="background:{bg};border-radius:50px;">'
            f'<a href="{href}" style="display:inline-block;padding:{pad};font-family:{FONT};font-size:{size + 1}px;font-weight:700;'
            f'color:{fg};text-decoration:none;border-radius:50px;">{label}</a></td></tr></table>')


def image(src, alt, href, width=600, radius=0, bg=None):
    bgs = f"background:{bg};" if bg else ""
    pcls = ' class="pimg"' if width < 600 else ""
    return (f'<a href="{href}" style="text-decoration:none;"><img src="{src}" alt="{alt}" width="{width}"{pcls} '
            f'style="display:block;width:100%;max-width:{width}px;height:auto;border:0;border-radius:{radius}px;{bgs}"/></a>')


def cropped_image(src, alt, href, top_pct, width=600, bottom_pct=0):
    """Image whose blank top margin is trimmed (negative margin inside an overflow:hidden wrapper).
    Clients that ignore negative margins (Outlook desktop) just show the full image."""
    return (f'<div style="overflow:hidden;"><a href="{href}" style="display:block;margin-top:-{top_pct}%;margin-bottom:-{bottom_pct}%;text-decoration:none;">'
            f'<img src="{src}" alt="{alt}" width="{width}" style="display:block;width:100%;max-width:{width}px;height:auto;border:0;"/></a></div>')


def announcement(s):
    """The promo-code bar above the header was removed (too busy); kept as a no-op."""
    return ""


def header(menu=True):
    links = [("Snack Boxes", BOXES_URL), ("Hormbles", HORMBLES_URL), ("Bulk Snacks", BULK_URL), ("Shop All", f"{SITE}/collections/shop-all-products")]
    nav = "".join(f'<td class="nav" style="padding:0 11px;"><a href="{u}" style="font-family:{FONT};font-size:15px;font-weight:600;color:#FFFFFF;text-decoration:none;white-space:nowrap;">{n}</a></td>' for n, u in links)
    logo = f'<a href="{SITE}" style="text-decoration:none;"><img src="{LOGO_WHITE}" alt="Snackify" width="170" style="display:block;width:170px;height:auto;border:0;margin:0 auto;"/></a>'
    if not menu:
        return tr(logo, GREEN, "26px 16px 26px")
    return tr(logo + f'<table align="center" {T} style="margin-top:16px;"><tr>{nav}</tr></table>', GREEN, "26px 16px 20px")


def hero(bg, title, sub, img, alt, href, cta, title_color="#FFFFFF", cta_bg=LIME, cta_fg="#FFFFFF", eyebrow=None, crop=None, crop_bottom=0, inset=0, heading_color=None, sub_color=None, img_radius=0):
    top = ""
    if eyebrow:
        top = text(eyebrow, 13, title_color, 700, mb=12, extra="letter-spacing:2px;text-transform:uppercase;")
    return (tr(top + heading(title, 52, heading_color or title_color, mb=14, cls="h1") + text(sub, 18, sub_color or title_color, 500, lh=27), bg, "44px 40px 24px" if img_radius else "44px 40px 6px")
            + tr(cropped_image(img, alt, href, crop, bottom_pct=crop_bottom) if crop else image(img, alt, href, 600, img_radius), bg, f"0 {inset}px" if inset else "0", cls="px" if inset else "")
            + tr(button(cta, href, cta_bg, cta_fg), bg, "28px 40px 40px"))


def code_card(code, product, price, href, accent=GREEN):
    inner = (f'<table width="100%" {T} style="border-collapse:separate;border:2px solid {accent};border-radius:24px;"><tr><td align="center" style="padding:26px 20px 28px;">'
             + text("Your code", 13, accent, 700, mb=6, extra="letter-spacing:2px;text-transform:uppercase;")
             + f'<div class="code" style="font-family:{HFONT};font-size:40px;line-height:48px;font-weight:700;letter-spacing:3px;color:{accent};word-break:break-all;">{code}</div>'
             + text(f'10% off the {product}: <s style="color:#9A9A9A;">{money(price)}</s> <b style="color:{accent};">{off10(price)}</b>', 16, TEXT, mb=18)
             + button("Shop Now", href) + '</td></tr></table>')
    return tr(inner, "#FFFFFF", "40px 40px 8px")


def product_cell(key, tile_bg="#F4F4F4", cta="Shop Now", width=260, price_note=None):
    name, price, img, url = P[key]
    price_html = price_note or money(price)
    return (f'<td class="stack" valign="top" width="50%" style="padding:8px;">'
            f'<table width="100%" {T} style="border-collapse:separate;"><tr><td style="background:{tile_bg};border-radius:20px;padding:0;">'
            f'{image(img, name, url, width, 20, tile_bg)}</td></tr>'
            f'<tr><td align="center" style="padding:14px 6px 0;">'
            f'<a href="{url}" style="font-family:{FONT};font-size:19px;line-height:24px;font-weight:700;color:{GREEN};text-decoration:none;">{nb(name)}</a>'
            f'{text(price_html, 16, TEXT, 500, mb=12, extra="margin-top:4px;")}'
            f'{button(cta, url, size=14, pad="11px 26px")}</td></tr></table></td>')


def grid(cells, bg="#FFFFFF", pad="8px 32px 36px"):
    rows = "".join(f"<tr>{''.join(cells[i:i+2])}</tr>" for i in range(0, len(cells), 2))
    return f'<tr><td class="px-s" style="background:{bg};padding:{pad};"><table width="100%" {T}>{rows}</table></td></tr>'


def section_title(title, sub=None, bg="#FFFFFF", pad="40px 40px 14px", color=GREEN, sub_color=TEXT):
    return tr(heading(title, 36, color, mb=8 if sub else 0) + (text(sub, 16, sub_color) if sub else ""), bg, pad)


def tiles(items, bg="#FFFFFF", pad="6px 32px 36px"):
    """Colored rounded tiles like the site's 'Better snacks for any lifestyle' row."""
    cells = ""
    for color, title, body, icon in items:
        cells += (f'<td class="stack" valign="top" width="{100//len(items)}%" style="padding:6px;">'
                  f'<table width="100%" {T} style="border-collapse:separate;"><tr><td class="tile" align="center" valign="middle" style="background:{color};border-radius:20px;padding:24px 14px;height:{TILE_H - 48}px;">'
                  f'{text(title, 20, "#FFFFFF", 700, mb=6, lh=25, extra="font-family:" + HFONT + ";", glue=False, scale=False)}{text(body, 14, "#FFFFFF", 500, lh=20)}</td></tr></table></td>')
    return f'<tr><td class="px-s" style="background:{bg};padding:{pad};"><table width="100%" {T}><tr>{cells}</tr></table></td></tr>'


def testimonial(quote, name, bg="#F4F4F4"):
    inner = (text("Customer Love", 13, GREEN, 700, mb=14, extra="letter-spacing:2px;text-transform:uppercase;")
             + text("★★★★★", 22, "#FCC103", mb=12)
             + text(f"“{quote}”", 19, TEXT, 500, lh=29, mb=12)
             + text(name, 15, GREEN, 700))
    return tr(inner, bg, "44px 48px")


def hormbles_block(title="Meet Hormbles Chormbles", sub="The candy bar that went to the gym. Rich chocolate packed with crunch, from the co-founder of RXBAR."):
    stats = (f'<table width="100%" {T} style="margin-top:6px;"><tr>'
             f'<td class="stack" width="50%" style="padding:6px;"><table width="100%" {T} style="border-collapse:separate;"><tr><td align="center" style="background:#FFFFFF;border-radius:20px;padding:18px 10px;">'
             f'{text("10g", 44, GREEN, 700, lh=46, extra="font-family:" + HFONT + ";")}{text("protein per bar", 14, TEXT, 600)}</td></tr></table></td>'
             f'<td class="stack" width="50%" style="padding:6px;"><table width="100%" {T} style="border-collapse:separate;"><tr><td align="center" style="background:#FFD731;border-radius:20px;padding:18px 10px;">'
             f'{text("0g", 44, DARK, 700, lh=46, extra="font-family:" + HFONT + ";")}{text("sugar", 14, DARK, 600)}</td></tr></table></td></tr></table>')
    return (tr(text("New at Snackify", 13, "#FFFFFF", 700, mb=10, extra="letter-spacing:2px;text-transform:uppercase;")
               + heading(title, 34, "#FFFFFF", mb=10) + text(sub, 17, "#FFFFFF", 500, lh=26), "#4CD0B9", "44px 44px 0")
            + tr(cropped_image(cdn("Hormbles_Homepage_Banner.png", 1200), "Hormbles Chormbles Protein Candy", HORMBLES_URL, HB_CROP), "#4CD0B9", "0 90px")
            + tr(stats, "#4CD0B9", "0 38px 6px")
            + grid([product_cell("bars", "#FFFFFF", price_note="From $3.50"), product_cell("minis", "#FFFFFF", price_note="From $7.29")], "#4CD0B9", "6px 32px 10px")
            + tr(button("Shop Hormbles", HORMBLES_URL, "#FFFFFF", GREEN), "#4CD0B9", "20px 40px 44px"))


def bulk_block():
    return (section_title("Stock Up with Bulk Snacks", "Office pantries, holiday parties and team gifting, by the case.", pad="44px 40px 14px")
            + grid([product_cell("bulk_minis"), product_cell("bulk_mammoth"),
                    product_cell("bulk_skout"), product_cell("bulk_fudge")], pad="4px 32px 10px")
            + tr(button("Shop Bulk Snacks", BULK_URL, GREEN), "#FFFFFF", "20px 40px 44px"))


def footer_mint():
    """Alternative footer in the style of the stat tiles: mint tint background, rounded white icon tiles, dark grey text."""
    def icon(href, src, alt):
        return (f'<td style="padding:0 6px;"><table {T} style="border-collapse:separate;"><tr><td align="center" style="background:#FFFFFF;border-radius:16px;padding:10px;">'
                f'<a href="{href}" style="text-decoration:none;"><img src="{src}" alt="{alt}" width="32" style="display:block;width:32px;height:auto;border:0;"/></a></td></tr></table></td>')
    icons = (f'<table align="center" {T}><tr>'
             + icon("https://www.linkedin.com/company/snackifycollective/home/", "https://cdn.klaviyomail.com/company/Lxwg3D/images/5497051a-d222-4dde-9577-5f516d3402cd.png", "LinkedIn")
             + icon("https://www.instagram.com/snackifycollective/", "https://d3k81ch9hvuctc.cloudfront.net/company/Lxwg3D/images/1bd4a4e9-592c-4cbb-ad69-d59342c288fc.png", "Instagram")
             + '</tr></table>')
    return (tr(text("Follow along", 18, "#4B5058", 700, mb=12, glue=False) + icons, "#E1F4EB", "32px 18px 12px")
            + tr(text("No longer want to receive these emails? {% unsubscribe %}.<br/>{{ organization.name }} {{ organization.full_address }}", 12, "#4B5058", lh=18, scale=False), "#E1F4EB", "6px 18px 28px"))


def footer(fine_print):
    """Matches the Black Friday campaign footer: lime-green strip, social icons, unsubscribe."""
    G = "#90C01D"
    icons = ('<table align="center" ' + T + '><tr>'
             '<td style="padding-right:10px;"><a href="https://www.linkedin.com/company/snackifycollective/home/" style="text-decoration:none;"><img src="https://cdn.klaviyomail.com/company/Lxwg3D/images/5497051a-d222-4dde-9577-5f516d3402cd.png" alt="LinkedIn" width="32" style="display:block;width:32px;height:auto;border:0;"/></a></td>'
             '<td><a href="https://www.instagram.com/snackifycollective/" style="text-decoration:none;"><img src="https://d3k81ch9hvuctc.cloudfront.net/company/Lxwg3D/images/1bd4a4e9-592c-4cbb-ad69-d59342c288fc.png" alt="Instagram" width="32" style="display:block;width:32px;height:auto;border:0;"/></a></td>'
             '</tr></table>')
    return ((tr(text(fine_print, 12, "#5E6B66", lh=18), "#FFFFFF", "6px 40px 24px") if fine_print else "")
            + tr(icons, G, "14px 18px 6px")
            + tr(text("No longer want to receive these emails? {% unsubscribe %}.<br/>{{ organization.name }} {{ organization.full_address }}", 10, "#FFFFFF", lh=14, scale=False), G, "8px 18px 16px"))


def page(title, preview, body):
    css = ("@import url('https://fonts.googleapis.com/css2?family=Rokkitt:wght@500;700;800&family=Instrument+Sans:wght@400;500;600;700&display=swap');"
           "@media only screen and (max-width:620px){"
           ".container{width:100%!important}"
           ".px{padding-left:22px!important;padding-right:22px!important}"
           ".px-s{padding-left:12px!important;padding-right:12px!important}"
           ".stack{display:block!important;width:100%!important;box-sizing:border-box}"
           ".nav{padding:0 6px!important}.nav a{font-size:12px!important}"
           ".code{font-size:27px!important;line-height:34px!important;letter-spacing:1px!important}"
           ".h1{font-size:40px!important;line-height:43px!important}"
           ".h2{font-size:30px!important;line-height:33px!important}"
           ".tile{height:auto!important}.pimg{max-width:100%!important}}")
    return ('<!DOCTYPE html>\n<html lang="en" xmlns="http://www.w3.org/1999/xhtml"><head><meta charset="utf-8"/>'
            '<meta name="viewport" content="width=device-width,initial-scale=1"/><meta name="x-apple-disable-message-reformatting"/>'
            '<meta name="color-scheme" content="light only"/>'
            f'<title>{title}</title><style>{css}</style></head>'
            '<body style="margin:0;padding:0;background:#F4F4F4;">'
            f'<div style="display:none;max-height:0;overflow:hidden;mso-hide:all;">{preview}&#847;&zwnj; &#847;&zwnj; &#847;&zwnj; &#847;&zwnj; &#847;&zwnj; &#847;&zwnj;</div>'
            f'<table width="100%" {T} style="background:#F4F4F4;"><tr><td align="center" style="padding:20px 0;">'
            f'<table class="container" width="600" {T} style="width:600px;max-width:600px;background:#FFFFFF;">'
            f'{body}</table></td></tr></table></body></html>')


H_FINE = "10% off the Holiday Celebration Box with code HOLIDAYSNACKS. Limited time."
F_FINE = "10% off the Family Care Package with code FAMILYSNACKS. Limited time."
HOL, FAM = P["holiday"], P["family"]

# ---------- Wellness Box helpers (site iconography, no emojis) ----------
WB_URL = f"{SITE}/collections/snack-boxes/products/wellness-box?variant=41809823989847"
WB_IMG = cdn("WellnessBox.png", 1200)
ICON = {  # line-art icons used on the site's lifestyle tiles (white) and trust row (green)
    "fitness": cdn("snackify_fitness_047ae860-80e8-4ee7-9f18-5e57309120cc.png", 200).split("?")[0],
    "produce": cdn("snackify_carrot_apple_719a842b-d606-493d-a793-8ad152b64c29.png", 200).split("?")[0],
    "desk": cdn("snackify_Office_snacks.png", 200).split("?")[0],
    "ship": cdn("icon-shipping.png", 200).split("?")[0],
    "guarantee": cdn("icon-guaranteed.png", 200).split("?")[0],
    "secure": cdn("icon-secure.png", 200).split("?")[0],
}
ICON_TILE_H = 240
TILE_INK = "#2A2B2B"  # near-black for text on bright tiles (kept distinct from the brand-grey swap)
# Brand sheet palette (Snackify one-sheet): lime, green, teal, coral, mint, charcoal, amber + text inks
B_LIME, B_GREEN, B_TEAL, B_CORAL, B_MINT, B_CHAR, B_AMBER = "#AEDE1D", "#008059", "#4DD0BA", "#FF8075", "#77D3A6", "#58595B", "#F1AF40"
INK, INK2, MINT_TINT = "#2A2A2A", "#4B5058", "#E1F4EB"
BTN_FG = INK  # dark text on lime buttons


def icon_tiles(items, bg="#FFFFFF", pad="6px 22px 36px", disc=False, ink="#FFFFFF"):
    """Site-style tiles: white line icon over title and text. Colors are dark enough for white text."""
    n = len(items)
    cells = ""
    for color, icon, title, body in items:
        icon_html = (f'<table align="center" {T} style="margin:0 auto 12px;"><tr><td align="center" valign="middle" width="64" height="64" style="width:64px;height:64px;background:{B_GREEN};border-radius:32px;">'
                     f'<img src="{ICON[icon]}" alt="" width="36" style="display:block;width:36px;height:auto;border:0;margin:0 auto;"/></td></tr></table>') if disc else \
                    f'<img src="{ICON[icon]}" alt="" width="52" style="display:block;width:52px;height:auto;border:0;margin:0 auto 12px;"/>'
        cells += (f'<td class="stack" valign="top" width="{100 // n}%" style="padding:6px;">'
                  f'<table width="100%" {T} style="border-collapse:separate;"><tr><td class="tile" align="center" valign="top" style="background:{color};border-radius:20px;padding:28px 10px 20px;height:{ICON_TILE_H - 48}px;">'
                  f'{icon_html}'
                  f'{text(title, 19, ink, 700, mb=6, lh=25, extra="font-family:" + HFONT + ";", glue=False, scale=False)}'
                  f'{text(body, 16, ink, 500, lh=22)}</td></tr></table></td>')
    return f'<tr><td class="px-s" style="background:{bg};padding:{pad};"><table width="100%" {T}><tr>{cells}</tr></table></td></tr>'


def trust_strip(bg=MINT_TINT):
    """The site's three trust icons with its own wording."""
    items = [("ship", "Ship to multiple addresses"), ("guarantee", "Satisfaction guaranteed"), ("secure", "Secure online checkout")]
    cells = "".join(
        f'<td class="stack" valign="top" width="33%" align="center" style="padding:8px 6px;">'
        f'<img src="{ICON[k]}" alt="" width="44" style="display:block;width:44px;height:auto;border:0;margin:0 auto 8px;"/>'
        f'{text(label, 16, GREEN, 700, lh=22, scale=False)}</td>' for k, label in items)
    return f'<tr><td class="px-s" style="background:{bg};padding:30px 22px;"><table width="100%" {T}><tr>{cells}</tr></table></td></tr>'


def stat_pair(a_num, a_label, b_num, b_label, bg="#FFFFFF"):
    def cell(num, label, tile_bg, num_color, label_color):
        return (f'<td class="stack" width="50%" style="padding:6px;"><table width="100%" {T} style="border-collapse:separate;"><tr>'
                f'<td align="center" style="background:{tile_bg};border-radius:20px;padding:22px 12px;">'
                f'{text(num, 44, num_color, 700, lh=48, extra="font-family:" + HFONT + ";", scale=False)}'
                f'{text(label, 16, label_color, 600, lh=24)}</td></tr></table></td>')
    inner = (f'<table width="100%" {T}><tr>' + cell(a_num, a_label, GREEN, "#FFFFFF", "#FFFFFF")
             + cell(b_num, b_label, B_AMBER, INK, INK) + '</tr></table>')
    return f'<tr><td class="px-s" style="background:{bg};padding:6px 32px 36px;">{inner}</td></tr>'


def cta_panel(title, body, label, bg=B_GREEN, fg="#FFFFFF", btn_bg=B_LIME, btn_fg=INK):
    return tr(heading(title, 36, fg, mb=12) + text(body, 18, fg, 500, lh=27, mb=24) + button(label, WB_URL, btn_bg, btn_fg), bg, "48px 40px 52px")


OFFICE_URL = f"{SITE}/pages/office-box"


def bulk_section(bg=MINT_TINT, card=B_LIME, ink=TILE_INK, btn_bg=B_GREEN, btn_fg="#FFFFFF"):
    """Bulk and gifting card for larger offices (links to the Office Box page)."""
    disc = (f'<table align="center" {T} style="margin:0 auto 14px;"><tr><td align="center" valign="middle" width="72" height="72" style="width:72px;height:72px;background:{B_GREEN};border-radius:36px;">'
            f'<img src="{ICON["desk"]}" alt="" width="40" style="display:block;width:40px;height:auto;border:0;margin:0 auto;"/></td></tr></table>')
    inner = (disc
             + heading("Ordering for a Bigger Office?", 34, ink, mb=12)
             + text("Stocking a large office or gifting a whole team? Order in bulk and ship to multiple addresses in one transaction. Contact us to place an order.", 18, ink, 500, lh=27, mb=24)
             + button("Contact Us to Order", OFFICE_URL, btn_bg, btn_fg))
    box = f'<table width="100%" {T}><tr><td style="padding:0 6px;"><table width="100%" {T} style="border-collapse:separate;"><tr><td align="center" style="background:{card};border-radius:20px;padding:36px 28px 40px;">{inner}</td></tr></table></td></tr></table>'
    return f'<tr><td class="px-s" style="background:{bg};padding:40px 22px 40px;">{box}</td></tr>'


EMAILS = [
    dict(  # 1 — Wed 12/16
        file="1-chocolate-covered-anything-day.html",
        name="Dec 2026 - National Chocolate Covered Anything Day (Wed 12/16)",
        subject="Happy National Chocolate Covered Anything Day 🍫",
        preview="Today everything gets dipped in chocolate. We went with protein candy.",
        body=(announcement("🍫 Happy National Chocolate Covered Anything Day!") + header()
              + hero("#4CD0B9", "Chocolate Covered Everything", "It's National Chocolate Covered Anything Day. We went with protein candy: 10g protein, 0g sugar, all crunch.",
                     cdn("Hormbles_Homepage_Banner.png", 1200), "Hormbles Chormbles Protein Candy", HORMBLES_URL, "Shop Hormbles Chormbles", eyebrow="December 16", crop=HB_CROP, inset=90)
              + section_title("Pick Your Chocolate", "Four Hormbles Chormbles flavors, all covered in rich chocolate.")
              + grid([f'<td class="stack" valign="top" width="50%" style="padding:8px;"><table width="100%" {T} style="border-collapse:separate;"><tr><td style="background:#FFD731;border-radius:20px;">{image(src, n, u, 260, 20)}</td></tr>'
                      f'<tr><td align="center" style="padding:12px 6px 0;"><a href="{u}" style="font-family:{FONT};font-size:19px;font-weight:700;color:{GREEN};text-decoration:none;">{n}</a></td></tr></table></td>'
                      for n, u, src in FLAVORS], pad="4px 32px 8px")
              + tr(button("Shop All Flavors", HORMBLES_URL), "#FFFFFF", "24px 40px 44px")
              + section_title("More Chocolate Covered Favorites", bg="#F4F4F4", pad="44px 40px 14px")
              + grid([product_cell("powercrunch", "#FFFFFF"), product_cell("iqbar", "#FFFFFF")], "#F4F4F4", "4px 32px 40px")
              + bulk_block()
              + footer(None))),
    dict(  # 2 — Fri 12/11
        file="2-holiday-box-email-1.html",
        name="Dec 2026 - Holiday Box 10% Off #1 (Fri 12/11)",
        subject="The sweetest gift is 10% off 🎁",
        preview="Take 10% off the Holiday Celebration Box with code HOLIDAYSNACKS.",
        body=(announcement("🎁 10% off the Holiday Celebration Box with code HOLIDAYSNACKS") + header()
              + hero("#FF003C", "The Sweetest Gift", "Joyful, premium snacks from emerging brands. Now 10% off with code HOLIDAYSNACKS.",
                     cdn("Holiday_2.png") + HV, HOL[0], HOL[3], "Shop the Holiday Box", eyebrow="Holiday gifting", inset=96)
              + code_card("HOLIDAYSNACKS", HOL[0], HOL[1], HOL[3], "#FF003C")
              + section_title("Celebrate Your People", "The Celebration Box turns everyday moments into ones your team will remember.", pad="36px 40px 14px")
              + tiles([("#FF8075", "Team Wins", "Close the year on a high note", "🏆"), ("#19AC80", "Thank-Yous", "Personal, thoughtful, never generic", "💌"), ("#FCC103", "Holiday Parties", "A box everyone digs into", "🎉")])
              + section_title("Smarter Snacking in Just One Click", "A box for everyone on your list.", bg="#F4F4F4", pad="44px 40px 14px")
              + grid([product_cell("holiday", "#FF003C", price_note=f'<s style="color:#9A9A9A;">{money(HOL[1])}</s> <b style="color:#FF003C;">{off10(HOL[1])}</b> with code'),
                      product_cell("office", "#FFFFFF"), product_cell("wellness", "#FFFFFF"), product_cell("gfv", "#FFFFFF")], "#F4F4F4", "4px 32px 40px")
              + testimonial("I purchased some Celebration boxes for my colleagues; complete with a card and bow. The feedback was really positive! Ordering was simple.", "Donald N.", "#FFFFFF")
              + bulk_block()
              + footer(H_FINE))),
    dict(  # 3 — Thu 12/17
        file="3-holiday-box-email-2.html",
        name="Dec 2026 - Holiday Box 10% Off #2 Reminder (Thu 12/17)",
        subject="Still gifting? The Holiday Box is 10% off ⏰",
        preview="Check off the whole list. HOLIDAYSNACKS takes 10% off the Holiday Celebration Box.",
        body=(announcement("⏰ Still gifting? 10% off with code HOLIDAYSNACKS") + header()
              + hero("#FF003C", "Still Need a Gift?", "One box checks off the whole list. Take 10% off the Holiday Celebration Box.",
                     cdn("Holiday_2.png") + HV, HOL[0], HOL[3], f"Get Yours for {off10(HOL[1])}", inset=96)
              + code_card("HOLIDAYSNACKS", HOL[0], HOL[1], HOL[3], GREEN)
              + section_title("Who's Getting One?", pad="36px 40px 14px")
              + tiles([("#19AC80", "The Team", "Holiday cheer for every desk", "💼"), ("#FF8075", "Your Clients", "A thank-you they'll actually eat", "🤝"), ("#33D794", "The Neighbors", "Way better than a candle", "🏡")])
              + hormbles_block("Stocking Stuffer Approved", "Hormbles Chormbles protein candy. Rich chocolate, real crunch, 10g protein and 0g sugar.")
              + footer(H_FINE))),
    dict(  # 4 — Sun 12/13
        file="4-family-care-package-email-1.html",
        name="Dec 2026 - Family Care Package 10% Off #1 (Sun 12/13)",
        subject="Snacks the whole family loves, 10% off 🏠",
        preview="The Family Care Package is 10% off with code FAMILYSNACKS.",
        body=(announcement("🏠 10% off the Family Care Package with code FAMILYSNACKS") + header()
              + hero("#76D5A9", "Snacks the Whole Family Loves", "A curated mix of high-quality snacks both kids and adults love. Now 10% off with code FAMILYSNACKS.",
                     cdn("FamilyBox.png"), FAM[0], FAM[3], "Shop the Family Box", GREEN, LIME, "#FFFFFF", eyebrow="Family Flavors", inset=96, heading_color="#FFFFFF")
              + code_card("FAMILYSNACKS", FAM[0], FAM[1], FAM[3], GREEN)
              + section_title("Made for Life at Home", pad="36px 40px 14px")
              + tiles([("#33D794", "Winter Break", "Fuel for the kids at home", "❄️"), ("#FCC103", "Movie Nights", "Snacks for the couch crew", "🍿"), ("#FF8075", "Holiday Visits", "Bring a box, be the favorite", "🎁")])
              + section_title("More Boxes for Everyone", bg="#F4F4F4", pad="44px 40px 14px")
              + grid([product_cell("family", "#76D5A9", price_note=f'<s style="color:#9A9A9A;">{money(FAM[1])}</s> <b>{off10(FAM[1])}</b> with code'),
                      product_cell("gfv", "#FFFFFF")], "#F4F4F4", "4px 32px 40px")
              + hormbles_block("Chocolate Everyone Agrees On", "Hormbles Chormbles protein candy: rich chocolate and real crunch with 10g protein and 0g sugar.")
              + testimonial("It's great to have options that won't destroy my waistline or my wallet when I'm on the go!!", "Antonio W.")
              + footer(F_FINE))),
    dict(  # 5 — Sat 12/19
        file="5-family-care-package-email-2.html",
        name="Dec 2026 - Family Care Package 10% Off #2 Reminder (Sat 12/19)",
        subject="Send some love home this holiday 💚",
        preview="Family Care Package, 10% off with FAMILYSNACKS. For loved ones near and far.",
        body=(announcement("💚 10% off the Family Care Package with code FAMILYSNACKS") + header()
              + hero("#76D5A9", "Send Some Love Home", "Show the people you miss that you're thinking of them. Delivered to their door, 10% off.",
                     cdn("FamilyBox.png"), FAM[0], FAM[3], f"Send One for {off10(FAM[1])}", GREEN, inset=96, heading_color="#FFFFFF", sub_color="#FFFFFF")
              + code_card("FAMILYSNACKS", FAM[0], FAM[1], FAM[3], GREEN)
              + section_title("Who's on Your List?", pad="36px 40px 14px")
              + tiles([("#19AC80", "College Kids", "Finals-week fuel from home", "🎓"), ("#FF8075", "Grandparents", "A sweet doorstep surprise", "💛"), ("#FCC103", "Remote Teams", "Care that reaches every home", "💻")])
              + bulk_block()
              + footer(F_FINE))),
    dict(  # 6 - Wellness Box: new year, better snacks
        file="6-wellness-box-new-year-better-snacks.html",
        name="Jan 2027 - Wellness Box #1 New Year, Better Snacks",
        subject="New year, better snacks",
        preview="The Wellness Box makes the good choice the easy one.",
        brand=True,
        body=(header(menu=False)
              + hero(B_TEAL, "New Year, Better Snacks", "Skip the willpower. The Wellness Box stocks your pantry with clean, high-protein snacks that make the good choice the easy one.",
                     WB_IMG, "Snackify Wellness Box", WB_URL, "Shop the Wellness Box", title_color=INK, cta_bg=B_GREEN, cta_fg="#FFFFFF", eyebrow="New year, new snack drawer", inset=96)
              + section_title("A Fresh Start, Already Packed", "Every box is curated from emerging brands with<br/>better-for-you in mind.", color=INK, sub_color=INK2, pad="44px 40px 14px")
              + icon_tiles([(B_GREEN, "fitness", "High Protein", "Snacks that keep you full between meals"),
                            (B_CHAR, "produce", "Clean Labels", "Brands that read the label so you don't have to"),
                            (B_GREEN, "desk", "Desk Ready", "Easy to grab on busy days")])
              + section_title("What's in the Box", "Fit-friendly snacks focused on clean ingredients,<br/>high protein and mindful energy.", bg=MINT_TINT, color=INK, sub_color=INK2, pad="44px 40px 14px")
              + stat_pair("11-13", "snacks in every box", "13-16", "servings to enjoy", bg=MINT_TINT)
              + cta_panel("Make January Easier", "One box, $39.99, and a snack drawer you can feel good about all month.", "Shop the Wellness Box")
              + trust_strip()
              + footer(None))),
    dict(  # 7 - Wellness Box: snacks don't have to be boring
        file="7-wellness-box-not-boring.html",
        grey_text=True,
        name="Jan 2027 - Wellness Box #2 Snacks Don't Have to Be Boring",
        subject="Healthy snacks that aren't boring",
        preview="Real flavor, clean ingredients and mindful energy in one box.",
        brand=True,
        body=(header(menu=False)
              + hero(B_LIME, "Snacks Don't Have to Be Boring", "Clean ingredients and real flavor can share a snack drawer. Meet the box that proves it.",
                     WB_IMG, "Snackify Wellness Box", WB_URL, "Shop the Wellness Box", title_color=INK, cta_bg=B_GREEN, cta_fg="#FFFFFF", eyebrow="Better for you, not boring", inset=96, img_radius=20)
              + section_title("Boring Snacks, Retired", "Better-for-you picks with personality, from brands you haven't tried yet.", color=INK, sub_color=INK2, pad="44px 40px 14px")
              + icon_tiles([(B_GREEN, "produce", "Real Food", "Short labels and food you recognize"),
                            (B_CHAR, "fitness", "Mindful Energy", "Fuel that lasts well<br/>past 3 pm")], pad="6px 22px 12px")
              + section_title("Discover Something New", "Every snack comes from an emerging brand, so you taste what the usual shelf never stocks.", bg=MINT_TINT, color=INK, sub_color=INK2, pad="44px 40px 14px")
              + stat_pair("11-13", "snacks in every box", "13-16", "servings to enjoy", bg=MINT_TINT)
              + cta_panel("Give Your Snack Drawer a Glow-Up", "Flavor-first, fit-friendly and ready to ship for $39.99.", "Shop the Wellness Box", bg=B_TEAL, fg=INK, btn_bg=B_GREEN, btn_fg="#FFFFFF")
              + trust_strip()
              + footer(None))),
    dict(  # 8 - Wellness Box: the office
        file="8-wellness-box-feel-good-gift.html",
        grey_text=True,
        name="Jan 2027 - Wellness Box #3 Office Wellness",
        subject="A healthier start to the year for your office",
        preview="Keep the whole office fueled with snacks that feel good.",
        brand=True,
        body=(header(menu=False)
              + hero(B_CORAL, "Make the Office a Little Healthier", "Give your coworkers a better snack drawer this year. The Wellness Box is full of clean, high-protein snacks that make a long day easier.",
                     WB_IMG, "Snackify Wellness Box", WB_URL, "Shop the Wellness Box", title_color=INK, cta_bg=B_GREEN, cta_fg="#FFFFFF", eyebrow="For the office", inset=96, img_radius=20)
              + section_title("Built for the Workday", "From the first meeting to the 3 pm slump.", color=INK, sub_color=INK2, pad="44px 40px 14px")
              + icon_tiles([(B_TEAL, "desk", "Desk Ready", "Easy to grab between meetings"),
                            (B_AMBER, "fitness", "Steady Energy", "Protein-forward fuel that lasts"),
                            (B_MINT, "produce", "Clean Eats", "Ingredients you can trust")], disc=True, ink=TILE_INK)
              + bulk_section()
              + trust_strip()
              + footer(None))),

]

if __name__ == "__main__":
    for e in EMAILS:
        html_out = page(e["subject"], e["preview"], e["body"])
        if e["file"].startswith("8-"):  # keep the three tiles the same height when stacked on phones
            html_out = html_out.replace(".tile{height:auto!important}", ".tile{height:215px!important}")
            html_out = html_out.replace("height:192px;", "height:215px;")  # roomy enough that a wrapped line can't stretch one tile
        if e.get("grey_text"):  # brand sheet dark grey (H3 #4B5058) in place of near-black
            html_out = html_out.replace("color:#2A2A2A", "color:#4B5058")
        if e.get("brand"):  # brand sheet fonts: Museo Slab headlines, Proxima Nova body (web-safe stand-ins follow)
            html_out = html_out.replace("'Rokkitt',Rockwell,'Roboto Slab','Courier New',Georgia,serif", "'Museo Slab','Rokkitt',Rockwell,'Roboto Slab',Georgia,serif")
            html_out = html_out.replace("'Instrument Sans','Helvetica Neue',Helvetica,Arial,sans-serif", "'Proxima Nova','Mulish','Helvetica Neue',Helvetica,Arial,sans-serif")
            html_out = html_out.replace("family=Instrument+Sans:wght@400;500;600;700", "family=Mulish:wght@400;500;600;700;800")
        (OUT / e["file"]).write_text(html_out)
        print(e["file"])
