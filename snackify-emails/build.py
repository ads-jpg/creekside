"""Builds the December 2026 Snackify campaign emails in the same HTML system as the BFCM 2026 templates."""
from pathlib import Path

OUT = Path(__file__).parent
SANS = "'Helvetica Neue',Helvetica,Arial,sans-serif"
SERIF = "Bitter,'Roboto Slab',Rockwell,Georgia,serif"

LOGO = "https://d3k81ch9hvuctc.cloudfront.net/company/Lxwg3D/images/b46cbdfb-d600-4ea6-9316-3a839137abfd.png"
HOLIDAY_URL = "https://www.snackify.co/collections/snack-boxes/products/celebration-box?variant=41809859149911"
HOLIDAY_IMG = "https://cdn.shopify.com/s/files/1/2616/9618/files/Holiday_Hover_1.png?width=1200"
HOLIDAY_IMG2 = "https://cdn.shopify.com/s/files/1/2616/9618/files/Holiday_2.png?width=1200"
FAMILY_URL = "https://www.snackify.co/products/family-care-package"
FAMILY_IMG = "https://cdn.shopify.com/s/files/1/2616/9618/files/FamilyBox.png?width=1200"
HORMBLES_URL = "https://www.snackify.co/products/hormble-chormbles-protein-candy-bars"
HORMBLES_IMG = "https://cdn.shopify.com/s/files/1/2616/9618/files/Hormbles_bar_Product.png?width=900"
MINIS_URL = "https://www.snackify.co/products/hormbles-chormbles-protein-candy-minis"
BULK_URL = "https://www.snackify.co/collections/bulk-snacks"  # confirm before sending
OFFICE_IMG = "https://cdn.shopify.com/s/files/1/2616/9618/files/OfficeBox_3.png?width=600"
FLAVORS = [
    ("Salted Fudge", "https://www.snackify.co/products/salted-fudge", "https://cdn.shopify.com/s/files/1/2616/9618/files/hormbles-chormbles-salted-fudge-2400.jpg?width=400"),
    ("Milk Chocolate", "https://www.snackify.co/products/milk-chocolate", "https://cdn.shopify.com/s/files/1/2616/9618/files/hormbles-chormbles-milk-chocolate-2400.jpg?width=400"),
    ("Peanut Butter", "https://www.snackify.co/products/peanut-butter", "https://cdn.shopify.com/s/files/1/2616/9618/files/hormbles-chormbles-peanut-butter-2400.jpg?width=400"),
    ("Peanut Caramel Nougat", "https://www.snackify.co/products/peanut-caramel-nougat-minis", "https://cdn.shopify.com/s/files/1/2616/9618/files/hc-pdp-sup-peanut-caramel-nougat-EDITED.jpg?width=400"),
]

TABLE = 'cellpadding="0" cellspacing="0" role="presentation" style="border-collapse:collapse{extra}"'


def t(extra=""):
    return TABLE.format(extra=("; " + extra) if extra else "")


def eyebrow(text, color, align="center", mb=10):
    return (f'<p style="margin:0 0 {mb}px;font-family:{SANS};font-size:13px;font-weight:800;letter-spacing:3px;'
            f'text-transform:uppercase;color:{color};text-align:{align};">{text}</p>')


def h(text, color, size=50, cls="h1", mb=14):
    lh = round(size * 1.1)
    return (f'<h1 class="{cls}" style="margin:0 0 {mb}px;font-family:{SERIF};font-size:{size}px;line-height:{lh}px;'
            f'font-weight:800;color:{color};text-align:center;">{text}</h1>')


def sub(text, color, size=19, font=SERIF, align="center", mb=8):
    return (f'<p style="margin:0 0 {mb}px;font-family:{font};font-size:{size}px;line-height:{round(size*1.47)}px;'
            f'color:{color};text-align:{align};">{text}</p>')


def button(label, href, bg, fg="#FFF", size=16, align="center"):
    return (f'<table align="{align}" {t()}><tr><td align="center" bgcolor="{bg}" style="background:{bg};border-radius:999px;">'
            f'<a href="{href}" style=\'text-decoration:none; display:inline-block; padding:15px 34px; font-family:"Helvetica Neue", Helvetica, Arial, sans-serif; '
            f'font-size:{size}px; font-weight:800; letter-spacing:0.5px; color:{fg}; border-radius:999px\'>{label}</a></td></tr></table>')


def img(src, alt, href, width, extra=""):
    return (f'<a href="{href}" style="text-decoration:none"><img alt="{alt}" src="{src}" '
            f'style="border:0; display:block; height:auto; max-width:100%; width:100%; border-radius:18px{extra}" width="{width}"/></a>')


def row(bg, inner, pad="40px 40px", align="center", px=True):
    cls = ' class="px"' if px else ""
    return f'<tr><td align="{align}"{cls} style="background:{bg};padding:{pad};">{inner}</td></tr>'


def hero(bg, eyebrow_txt, eyebrow_color, headline, subline, hero_img, hero_alt, href, cta, cta_bg, cta_fg="#FFF", text_color="#FFFFFF"):
    return (row(bg, eyebrow(eyebrow_txt, eyebrow_color) + h(headline, text_color) + sub(subline, text_color), "40px 40px 8px")
            + row(bg, img(hero_img, hero_alt, href, 520), "14px 40px 10px", px=False)
            + row(bg, button(cta, href, cta_bg, cta_fg), "22px 40px 44px"))


def product_card(section_bg, img_src, img_bg, href, kicker, kicker_color, name, price_line, code, blurb, cta, cta_bg):
    left = (f'<td class="stack" style="padding:16px;" valign="middle" width="46%">'
            f'{img(img_src, name, href, 240, "; border-radius:14px; background:" + img_bg)}</td>')
    right = (f'<td class="stack" style="padding:16px 22px 22px 6px;" valign="middle" width="54%">'
             + eyebrow(kicker, kicker_color, "left", 6)
             + f'<div style="font-family:{SERIF};font-size:26px;line-height:30px;font-weight:800;color:#1D2B26;margin-bottom:6px;">'
               f'<a href="{href}" style="text-decoration:none; color:#1D2B26">{name}</a></div>'
             + f'<div style="margin:2px 0 10px;"><span style="font-family:{SERIF};font-size:34px;font-weight:800;color:{kicker_color};">{price_line}</span><br/>'
               f'<span style="font-family:{SANS};font-size:13px;font-weight:800;letter-spacing:1.5px;color:#5E6B66;">WITH CODE {code}</span></div>'
             + sub(blurb, "#5E6B66", 15, SANS, "left", 16)
             + button(cta, href, cta_bg, size=14, align="left") + '</td>')
    card = f'<table {t("background:#FFF; border-radius:18px")} width="100%"><tr>{left}{right}</tr></table>'
    return row(section_bg, card, "40px 30px", align="left")


def three_up(bg, card_bg, title_color, body_color, items, border=""):
    cells = ""
    for icon, title, body in items:
        cells += (f'<td class="stack" style="padding:6px;" valign="top" width="33%"><table {t("background:" + card_bg + "; border-radius:14px" + border)} width="100%">'
                  f'<tr><td align="center" style="padding:22px 12px 24px;font-family:{SANS};">'
                  f'<div style="font-size:26px;line-height:28px;">{icon}</div>'
                  f'<div style="font-family:{SERIF};font-size:19px;line-height:23px;font-weight:800;color:{title_color};margin:12px 0 6px;">{title}</div>'
                  f'<div style="font-size:14px;line-height:20px;color:{body_color};">{body}</div></td></tr></table></td>')
    return f'<tr><td style="background:{bg};padding:10px 24px 30px;"><table {t()} width="100%"><tr>{cells}</tr></table></td></tr>'


def code_box(code, line, color="#199A7B"):
    inner = (f'<table {t()} width="100%"><tr><td align="center" style="background:#FFFFFF;border:2px dashed {color};border-radius:14px;padding:20px 16px;font-family:{SANS};">'
             f'<div style="font-size:13px;font-weight:800;letter-spacing:3px;text-transform:uppercase;color:#1D2B26;">Use code at checkout</div>'
             f'<div style="font-family:{SERIF};font-size:44px;line-height:54px;font-weight:800;letter-spacing:4px;color:{color};">{code}</div>'
             f'<div style="font-size:14px;color:#5E6B66;">{line}</div></td></tr></table>')
    return row("#FFFFFF", inner, "40px 40px 20px", align="left")


def hormbles_section(headline="Meet the Candy Bar That Went to the Gym", kicker="Hormbles Chormbles"):
    stats = (f'<table {t("margin-top:16px")} width="100%"><tr>'
             f'<td class="stack" style="padding:6px;" valign="top" width="50%"><table {t("background:#AED545; border-radius:12px")} width="100%"><tr><td align="center" style="padding:18px 10px;font-family:{SANS};"><div style="font-size:36px;line-height:40px;font-weight:900;color:#0A6B52;">10g</div><div style="font-size:14px;font-weight:700;color:#0A6B52;">protein per bar</div></td></tr></table></td>'
             f'<td class="stack" style="padding:6px;" valign="top" width="50%"><table {t("background:#FFD21F; border-radius:12px")} width="100%"><tr><td align="center" style="padding:18px 10px;font-family:{SANS};"><div style="font-size:36px;line-height:40px;font-weight:900;color:#3B2A12;">0g</div><div style="font-size:14px;font-weight:700;color:#3B2A12;">sugar</div></td></tr></table></td>'
             f'</tr></table>')
    card = (f'<table {t("background:#0A6B52; border-radius:18px")} width="100%"><tr><td style="padding:26px 18px 22px;">'
            f'<div style="text-align:center;font-family:{SERIF};font-size:26px;line-height:30px;font-weight:800;color:#FFFFFF;">Tastes like candy.<br/><span style="color:#AED545;">Built like a snack.</span></div>'
            + stats + sub('Rich chocolate packed with crispy protein pieces, from the co-founder of RXBAR. <span style="color:#AED545;font-weight:700;">Just chocolate.</span>', "#FFFFFF", 15, SANS, mb=0)
            + '</td></tr></table>')
    return (row("#4DD0BA", eyebrow(kicker, "#0A6B52") + h(headline, "#0A6B52", 34, "h2", 10)
                + sub("Protein candy bars and Minis, made to share (or not).", "#0A6B52", 18, mb=0), "44px 40px 18px")
            + row("#4DD0BA", img(HORMBLES_IMG, "Hormbles Chormbles Protein Candy Bars", HORMBLES_URL, 520, "; background:#FFF"), "16px 40px 6px", px=False)
            + f'<tr><td style="background:#4DD0BA;padding:16px 34px 8px;">{card}</td></tr>'
            + row("#4DD0BA", button("Shop Hormbles →", HORMBLES_URL, "#0A6B52"), "24px 40px 44px"))


def bulk_section():
    left = (f'<td class="stack" style="padding:16px;" valign="middle" width="40%">'
            f'{img(OFFICE_IMG, "Bulk snacks", BULK_URL, 200, "; border-radius:14px")}</td>')
    right = (f'<td class="stack" style="padding:16px 22px 22px 6px;" valign="middle" width="60%">'
             + eyebrow("Snacks by the case", "#37944A", "left", 6)
             + f'<div style="font-family:{SERIF};font-size:24px;line-height:28px;font-weight:800;color:#1D2B26;margin-bottom:6px;">Stocking up for the holidays?</div>'
             + sub("Buy your favorite snacks in bulk for the office pantry, holiday parties and team gifting.", "#5E6B66", 15, SANS, "left", 16)
             + button("Shop Bulk Snacks →", BULK_URL, "#90C01D", size=14, align="left") + '</td>')
    card = f'<table {t("background:#F4F4F2; border-radius:18px")} width="100%"><tr>{left}{right}</tr></table>'
    return row("#FFFFFF", card, "36px 30px 10px", align="left")


def flavor_grid(bg, card_bg, text_color, border="; border:1px solid #E6DCCF"):
    rows = ""
    for i in range(0, 4, 2):
        cells = ""
        for name, href, src in FLAVORS[i:i + 2]:
            cells += (f'<td style="padding:6px;" valign="top" width="50%"><table {t("background:" + card_bg + border + "; border-radius:14px")} width="100%"><tr><td align="center" style="padding:10px 10px 14px;">'
                      f'<a href="{href}" style="text-decoration:none"><img alt="{name}" src="{src}" style="border:0; display:block; height:auto; max-width:100%; width:100%; border-radius:10px" width="160"/></a>'
                      f'<div style="font-family:{SERIF};font-size:15px;line-height:19px;font-weight:800;color:{text_color};margin-top:10px;"><a href="{href}" style="text-decoration:none; color:{text_color}">{name}</a></div></td></tr></table></td>')
        rows += f'<tr>{cells}</tr>'
    return f'<tr><td style="background:{bg};padding:16px 24px 8px;"><table {t()} width="100%">{rows}</table></td></tr>'


def footer(fine_print):
    return (row("#FFFFFF", fine_print, "6px 40px 24px").replace(
                'style="background:#FFFFFF;padding:6px 40px 24px;"',
                f'style="background:#FFFFFF;padding:6px 40px 24px;font-family:{SANS};font-size:12px;line-height:18px;color:#5E6B66;"')
            + f'<tr><td align="center" class="px" style="background:#90C01D;padding:14px 18px 6px;"><table align="center" {t()}><tr>'
              '<td style="padding-right:10px;"><a href="https://www.linkedin.com/company/snackifycollective/home/" style="text-decoration:none"><img alt="LinkedIn" src="https://cdn.klaviyomail.com/company/Lxwg3D/images/5497051a-d222-4dde-9577-5f516d3402cd.png" style="border:0; display:block; height:auto; max-width:100%; width:32px" width="32"/></a></td>'
              '<td><a href="https://www.instagram.com/snackifycollective/" style="text-decoration:none"><img alt="Instagram" src="https://d3k81ch9hvuctc.cloudfront.net/company/Lxwg3D/images/1bd4a4e9-592c-4cbb-ad69-d59342c288fc.png" style="border:0; display:block; height:auto; max-width:100%; width:32px" width="32"/></a></td>'
              '</tr></table></td></tr>'
            + f'<tr><td align="center" class="px" style="background:#90C01D;padding:8px 18px 16px;font-family:{SANS};font-size:10px;line-height:14px;color:#FFFFFF;"> No longer want to receive these emails? {{% unsubscribe %}}.<br/>{{{{ organization.name }}}} {{{{ organization.full_address }}}}\n</td></tr>')


def page(title, preview, body):
    css = ("@media only screen and (max-width: 620px) {\n    .container {\n        width: 100% !important\n        }\n    .px {\n        padding-left: 20px !important;\n        padding-right: 20px !important\n        }\n"
           "    .stack {\n        display: block !important;\n        width: 100% !important;\n        box-sizing: border-box\n        }\n    .hide-m {\n        display: none !important\n        }\n"
           "    .h1 {\n        font-size: 40px !important;\n        line-height: 44px !important\n        }\n    .h2 {\n        font-size: 30px !important;\n        line-height: 34px !important\n        }\n    }")
    return ('<!DOCTYPE html>\n<html lang="en" xmlns="http://www.w3.org/1999/xhtml"><head><meta charset="utf-8"/><meta content="width=device-width,initial-scale=1" name="viewport"/>'
            f'<meta name="x-apple-disable-message-reformatting"/><meta content="light only" name="color-scheme"/><title>{title}</title><style>{css}</style></head>'
            f'<body style="background:#F5F5F7; margin:0; padding:0"><div style="display:none;max-height:0;overflow:hidden;mso-hide:all;">{preview}͏‌ ͏‌ ͏‌ ͏‌ ͏‌ ͏‌ </div>'
            f'<table {t("background:#F5F5F7")} width="100%"><tr><td align="center" style="padding:24px 0 20px;">'
            f'<table class="container" {t("width:600px; max-width:600px; background:#fff")} width="600">'
            f'<tr><td align="center" style="background:#FFFFFF;padding:30px 20px 18px;"><a href="https://www.snackify.co" style="text-decoration:none"><img alt="Snackify" src="{LOGO}" style="border:0; display:block; height:auto; max-width:100%; width:160px" width="160"/></a></td></tr>'
            f'{body}</table></td></tr></table></body></html>')


HOLIDAY_FINE = "10% off the Holiday Celebration Box with code HOLIDAYSNACKS. Limited time."
FAMILY_FINE = "10% off the Family Care Package with code FAMILYSNACKS. Limited time."

EMAILS = []

# 1. National Chocolate Covered Anything Day (Wed 12/16)
EMAILS.append(dict(
    file="1-chocolate-covered-anything-day.html",
    name="Dec 2026 - National Chocolate Covered Anything Day (Wed 12/16)",
    subject="Happy National Chocolate Covered Anything Day 🍫",
    preview="The one holiday where chocolate on everything is the rule. Hormbles Chormbles are calling.",
    body=(
        row("#3B2A12", eyebrow("December 16 · It's a real holiday", "#FFD21F") + h("National Chocolate<br/>Covered Anything Day", "#FFFFFF")
            + sub("Today, chocolate goes on everything. We started with protein.", "#FFFFFF"), "40px 40px 8px")
        + row("#3B2A12", img(HORMBLES_IMG, "Hormbles Chormbles Protein Candy Bars", HORMBLES_URL, 520, "; background:#FFF"), "14px 40px 10px", px=False)
        + row("#3B2A12", button("Celebrate with Hormbles →", HORMBLES_URL, "#FFD21F", "#3B2A12"), "22px 40px 30px")
        + row("#3B2A12", h("Chocolate covered, protein packed.", "#FFFFFF", 30, "h2", 6), "10px 30px 8px")
        + three_up("#3B2A12", "#4A3619", "#FFFFFF", "#E8DCC8", [
            ("🍫", "Real chocolate", "Rich, candy-bar style coating"),
            ("💪", "10g protein", "Crispy protein pieces inside"),
            ("🚫", "0g sugar", "All the candy, none of the crash")], "; border:1px solid #5A4424")
        + row("#F4F4F2", eyebrow("Pick your chocolate", "#3B2A12") + h("Which flavor are you?", "#3B2A12", 32, "h2", 6)
              + sub("Four ways to celebrate today (and every day after).", "#5E6B66", 15, SANS, mb=0), "42px 30px 10px")
        + flavor_grid("#F4F4F2", "#FFFFFF", "#3B2A12")
        + row("#F4F4F2", button("Shop All Flavors →", HORMBLES_URL, "#3B2A12"), "20px 40px 40px")
        + product_card("#D92F56", HOLIDAY_IMG2, "#FF003C", HOLIDAY_URL, "Chocolate & more", "#FF003C", "Holiday Celebration Box",
                       "10% off", "HOLIDAYSNACKS", "Festive bites (chocolate included) from emerging brands.", "Get 10% Off →", "#FF003C")
        + bulk_section()
        + code_box("HOLIDAYSNACKS", "10% off the Holiday Celebration Box", "#3B2A12")
        + footer(HOLIDAY_FINE)
    )))

# 2. Holiday Box #1 (Fri 12/11)
EMAILS.append(dict(
    file="2-holiday-box-email-1.html",
    name="Dec 2026 - Holiday Box 10% Off #1 (Fri 12/11)",
    subject="Your holiday gifting just got easier (10% off) 🎁",
    preview="Take 10% off the Holiday Celebration Box with code HOLIDAYSNACKS.",
    body=(
        hero("#D92F56", "Holiday gifting · 10% off", "#FFE0E8", "Gifts They'll<br/>Actually Eat",
             'Take 10% off the Holiday Celebration Box with code <b style="background:#FFFFFF;color:#D92F56;padding:0 6px;">HOLIDAYSNACKS</b>',
             HOLIDAY_IMG, "Holiday Celebration Box", HOLIDAY_URL, "Shop the Holiday Box →", "#AED545")
        + row("#F4F4F2", h("What's inside the box?", "#199A7B", 34, "h2", 6)
              + sub("A festive mix that makes every gift feel personal.", "#5E6B66", 16, mb=0), "40px 30px 10px")
        + three_up("#F4F4F2", "#FFFFFF", "#1D2B26", "#5E6B66", [
            ("🎁", "11–13 snacks", "Premium sweet &amp; savory picks"),
            ("🌱", "Emerging brands", "Discoveries they won't find at the store"),
            ("🎄", "Holiday ready", "Team wins, thank-yous &amp; parties")])
        + product_card("#F4F4F2", HOLIDAY_IMG2, "#FF003C", HOLIDAY_URL, "Our #1 holiday gift", "#FF003C", "Holiday Celebration Box",
                       "10% off", "HOLIDAYSNACKS", "Festive bites from emerging brands. No elf required.", "Get 10% Off →", "#FF003C")
        + hormbles_section("Stocking Stuffer Approved", "Add some chocolate")
        + bulk_section()
        + code_box("HOLIDAYSNACKS", "10% off the Holiday Celebration Box", "#D92F56")
        + footer(HOLIDAY_FINE)
    )))

# 3. Holiday Box #2 (Thu 12/17)
EMAILS.append(dict(
    file="3-holiday-box-email-2.html",
    name="Dec 2026 - Holiday Box 10% Off #2 Reminder (Thu 12/17)",
    subject="Still need a gift? 10% off the Holiday Box ⏰",
    preview="Check off your list before the holidays. HOLIDAYSNACKS takes 10% off.",
    body=(
        hero("#199A7B", "Don't wait · 10% off", "#AED545", "Your List Called.<br/>It Wants Snacks.",
             'Still gifting? Take 10% off the Holiday Celebration Box with code <b style="background:#FFFFFF;color:#199A7B;padding:0 6px;">HOLIDAYSNACKS</b>',
             HOLIDAY_IMG, "Holiday Celebration Box", HOLIDAY_URL, "Get 10% Off →", "#AED545")
        + row("#F4F4F2", h("One box. Whole list.", "#199A7B", 34, "h2", 6)
              + sub("The easy gift for everyone you forgot (we won't tell).", "#5E6B66", 16, mb=0), "40px 30px 10px")
        + three_up("#F4F4F2", "#FFFFFF", "#1D2B26", "#5E6B66", [
            ("👔", "The boss", "A thank-you that's actually eaten"),
            ("💻", "The team", "Holiday cheer for every desk"),
            ("🏠", "The neighbors", "Way better than another candle")])
        + product_card("#F4F4F2", HOLIDAY_IMG2, "#FF003C", HOLIDAY_URL, "Last-minute hero", "#FF003C", "Holiday Celebration Box",
                       "10% off", "HOLIDAYSNACKS", "11–13 premium snacks, wrapped in holiday spirit.", "Shop Now →", "#FF003C")
        + hormbles_section()
        + bulk_section()
        + code_box("HOLIDAYSNACKS", "10% off the Holiday Celebration Box")
        + footer(HOLIDAY_FINE)
    )))

# 4. Family Care Package #1 (Sun 12/13)
EMAILS.append(dict(
    file="4-family-care-package-email-1.html",
    name="Dec 2026 - Family Care Package 10% Off #1 (Sun 12/13)",
    subject="Snacks for the whole crew 🏠 10% off",
    preview="The Family Care Package is 10% off with code FAMILYSNACKS.",
    body=(
        hero("#74D3A9", "For the whole family · 10% off", "#0A6B52", "Snacks for<br/>the Whole Crew",
             'Take 10% off the Family Care Package with code <b style="background:#FFFFFF;color:#0A6B52;padding:0 6px;">FAMILYSNACKS</b>',
             FAMILY_IMG, "Family Care Package", FAMILY_URL, "Shop the Family Box →", "#0A6B52", text_color="#0A6B52")
        + row("#F4F4F2", h("Made for home.", "#199A7B", 34, "h2", 6)
              + sub("A box everyone can dig into over the holiday break.", "#5E6B66", 16, mb=0), "40px 30px 10px")
        + three_up("#F4F4F2", "#FFFFFF", "#1D2B26", "#5E6B66", [
            ("🍿", "Movie nights", "Snacks for the couch crew"),
            ("🎮", "Winter break", "Fuel for the kids at home"),
            ("🚗", "Road trips", "Holiday travel, sorted")])
        + product_card("#F4F4F2", FAMILY_IMG, "#74D3A9", FAMILY_URL, "Family favorite", "#199A7B", "Family Care Package",
                       "10% off", "FAMILYSNACKS", "Snacks for home, picked for kids and grown-ups alike.", "Get 10% Off →", "#199A7B")
        + hormbles_section("Chocolate the Whole Family Can Agree On", "Add Hormbles")
        + bulk_section()
        + code_box("FAMILYSNACKS", "10% off the Family Care Package")
        + footer(FAMILY_FINE)
    )))

# 5. Family Care Package #2 (Sat 12/19)
EMAILS.append(dict(
    file="5-family-care-package-email-2.html",
    name="Dec 2026 - Family Care Package 10% Off #2 Reminder (Sat 12/19)",
    subject="Send some love home this holiday 💚",
    preview="Family Care Package, 10% off with FAMILYSNACKS. Perfect for loved ones near and far.",
    body=(
        hero("#0A6B52", "Near or far · 10% off", "#AED545", "Send Some<br/>Love Home",
             'Ship a Family Care Package to the people you miss. 10% off with <b style="background:#FFFFFF;color:#0A6B52;padding:0 6px;">FAMILYSNACKS</b>',
             FAMILY_IMG, "Family Care Package", FAMILY_URL, "Send a Care Package →", "#AED545")
        + row("#F4F4F2", h("Who's getting one?", "#199A7B", 34, "h2", 6)
              + sub("A care package says “thinking of you” better than a text.", "#5E6B66", 16, mb=0), "40px 30px 10px")
        + three_up("#F4F4F2", "#FFFFFF", "#1D2B26", "#5E6B66", [
            ("🎓", "College kids", "Finals-week fuel, from home"),
            ("👵", "Grandparents", "A sweet surprise on the doorstep"),
            ("💻", "Remote teams", "Holiday cheer for every home office")])
        + product_card("#F4F4F2", FAMILY_IMG, "#74D3A9", FAMILY_URL, "Send some love", "#D92F56", "Family Care Package",
                       "10% off", "FAMILYSNACKS", "A box of favorites for home, delivered to their door.", "Send Some Love →", "#D92F56")
        + hormbles_section()
        + bulk_section()
        + code_box("FAMILYSNACKS", "10% off the Family Care Package", "#0A6B52")
        + footer(FAMILY_FINE)
    )))

if __name__ == "__main__":
    for e in EMAILS:
        (OUT / e["file"]).write_text(page(e["subject"], e["preview"], e["body"]))
        print(e["file"])
