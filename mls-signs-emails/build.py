#!/usr/bin/env python3
"""Builds the MLS Signs emails into ./html. Links and images point at the Shopify store at mlssigns.com."""
import pathlib
from html import escape

BLUE, ACCENT, NAVY, DARK, GRAY, LIGHT, BG = "#004fc7", "#007aff", "#0b1f55", "#232323", "#676767", "#eaf4ff", "#eef1f5"
FONT = "Arial,Helvetica,sans-serif"
SITE = "https://mlssigns.com/"
CDN = SITE + "cdn/shop/files/"
LOGO = CDN + "768_Pixels_High_-_Site_Logo.png?width=500"
BANNER = CDN + "2026-11-23-_Shopify_Athens_Theme_1920x720_73f2f5b6-9b70-4f4a-9f1e-0b3643ee9e36.png?width=1200"
SIGNS, CUSTOM = "pages/signs-collection-page", "products/18x24-yard-sign-copy"

# key: (name, path, image file, blurb)
P = {
 "yard": ("Custom Yard Signs", CUSTOM, "yard-sign_1_400x400_89ba18a0-7a09-4c14-803b-81c087dd874c.jpg", "Your name and brand, in the size you need."),
 "acm": ("Real Estate Panels", SIGNS, "18x24.jpg", "ACM panels for a more permanent look."),
 "frame": ("Angle Iron H-Frames", "pages/angle-iron-frames", "F-18242USA.jpg", "One or two rider slots."),
 "aframe": ("A-Frames", "pages/a-frames", "F-853W-ProductImagesTemplate36ptFont400x4400.jpg", "Point open house traffic your way."),
 "lbb": ("Lock Box Buddy&reg;", "products/lock-box-buddy%C2%AE", "LBB-101-JPG400x400.jpg", "A favorite for the lockbox."),
 "rider": ("Custom Sign Riders", "products/custom-signs-copy", "Sign_Riders_Custom_400x400_b3de5d68-1592-4803-99eb-fbee825f610a.jpg", "Your name, your extension, your message."),
 "stock": ("Stock Sign Riders", "pages/sign-riders-stock", "CategoryImage-SR-OPENHOUSE.gif?width=480", "Open House, Sold, Pending and more."),
 "hanger": ("Lock Box Billboard", "products/lock-box-billboard-for-supra-custom-branded", "LBBBC-104-KellerWilliamsSnipit400x400.jpg", "Custom branded, made for SUPRA."),
 "bag": ("Sign Bag", "products/sign-bag", "2pics400x400.jpg", "Keep signs protected in your trunk."),
 "brochure": ("Brochure Box", "products/lightweight-brochure-box", "BB-901.webp?width=480", "Leave flyers at the curb."),
 "bundle": ("Yard Sign Bundle", "products/yard-sign-bundle", "CS-YardSignBundle.jpg", "10 custom yard signs and 10 lawn stakes, $99."),
}

def row(inner, pad="0 32px 20px", bg="#ffffff", align="center"):
    return f'<tr><td align="{align}" bgcolor="{bg}" style="padding:{pad};color:{DARK};font-size:16px;line-height:1.55">{inner}</td></tr>'

def button(text, url, color=BLUE):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center"><tr><td bgcolor="{color}" style="border-radius:6px">'
            f'<a href="{url}" style="display:inline-block;padding:15px 38px;font-size:16px;font-weight:bold;color:#ffffff;text-decoration:none">{text}</a></td></tr></table>')

def hero(kicker, headline, sub):
    return row(f'<div style="font-size:13px;letter-spacing:2px;text-transform:uppercase;color:{LIGHT};font-weight:bold">{kicker}</div>'
               f'<h1 style="margin:12px 0;font-size:34px;line-height:1.15;color:#ffffff">{headline}</h1>'
               f'<div style="color:#ffffff;font-size:17px">{sub}</div>', "36px 32px", NAVY)

def banner(alt, path):
    return row(f'<a href="{SITE}{path}"><img src="{BANNER}" width="600" alt="{alt}" style="display:block;width:100%;height:auto"></a>', "0")

def proof():
    return row("<b>Fast turnaround &nbsp;&bull;&nbsp; Premium materials &nbsp;&bull;&nbsp; Free artwork check</b><br>Rated 4.9 on Trustpilot by real estate pros", "18px 24px", LIGHT)

def text(t): return row(f"<div>{t}</div>", "26px 32px 18px")

def code():
    return row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="border:2px dashed {BLUE};border-radius:8px;padding:16px">'
               f'Take 10% off your first order with code<br><span style="font-size:28px;font-weight:bold;letter-spacing:3px;color:{BLUE}">WELCOME10</span></td></tr></table>')

def grid(keys):
    out = []
    for i in range(0, len(keys), 2):
        cells = ""
        for k in keys[i:i+2]:
            name, slug, img, blurb = P[k]
            url, alt = SITE + slug, escape(name.replace("&reg;", ""), quote=True)
            cells += (f'<td class="col" width="50%" valign="top" align="center" style="padding:10px;">'
                      f'<a href="{url}"><img src="{CDN}{img.split("?")[0]}?width=480" width="240" alt="{alt}" style="display:block;width:100%;max-width:240px;height:auto;border:1px solid {BG};border-radius:8px"></a>'
                      f'<div style="font-weight:bold;font-size:16px;color:{DARK};padding-top:10px">{name}</div>'
                      f'<div style="font-size:14px;color:{GRAY};padding:2px 0 8px">{blurb}</div>'
                      f'<a href="{url}" style="font-size:14px;font-weight:bold;color:{BLUE}">Shop now &rarr;</a></td>')
        out.append(row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{cells}</tr></table>', "0 22px 8px"))
    return "".join(out)

def cta(label, path="", note=""):
    return row(button(label, SITE + path) + (f'<div style="font-size:13px;color:{GRAY};padding-top:12px">{note}</div>' if note else ""), "14px 32px 32px")

def page(preheader, blocks):
    logo = row(f'<a href="{SITE}"><img src="{LOGO}" width="220" alt="MLSsigns.com" style="display:block;width:220px;height:auto"></a>', "24px")
    foot = row(f'<a href="https://www.instagram.com/mlssigns" style="color:{LIGHT}">Instagram</a> &nbsp;|&nbsp; <a href="https://www.facebook.com/profile.php?id=61576733397757" style="color:{LIGHT}">Facebook</a><br><br>'
               '{{ organization.name }} {{ organization.full_address }}<br>'
               f'<a href="{{% unsubscribe_link %}}" style="color:{LIGHT}">Unsubscribe</a>', "26px 24px", NAVY).replace(f"color:{DARK};font-size:16px", "color:#ffffff;font-size:12px")
    return ('<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<style>td{font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.55;color:#232323}@media(max-width:480px){.col{display:block!important;width:100%!important;box-sizing:border-box}}</style></head>'
            f'<body style="margin:0;padding:0;background:{BG}"><div style="display:none;max-height:0;overflow:hidden">{preheader}</div>'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" bgcolor="{BG}"><tr><td align="center" style="padding:20px 8px">'
            '<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px">'
            + logo + "".join(blocks) + foot + "</table></td></tr></table></body></html>")

# file: (subject, preview text, blocks)
EMAILS = {
 "welcome-1": ("Welcome to MLS Signs. Here's 10% off", "Signs, frames and riders for your next listing.", [
   banner("Custom real estate signs from MLSsigns.com", SIGNS),
   hero("Welcome to MLS Signs", "Signs built to get your listing noticed", "Custom signs, frames, riders and accessories."),
   text("First impressions start at the curb. We help real estate pros put their name in front of the neighborhood with signs that look the part."),
   code(), cta("Shop signs", SIGNS), grid(["yard", "frame", "rider", "lbb"]), proof()]),
 "welcome-2": ("Your sign is your first showing", "Buyers see it before they see the house.", [
   hero("Custom signs", "Your sign is your first showing", "Make it unmistakably yours."),
   text("Buyers see your sign before they see the front door. Choose your size, add your name, number and brokerage, and set it on a frame built for the job. We check your artwork for free."),
   grid(["yard", "acm", "frame", "aframe"]), code(), cta("Design your sign", CUSTOM), proof()]),
 "welcome-3": ("The little things that keep a listing moving", "Riders, Lock Box Buddy and more.", [
   hero("Agent essentials", "Ready for every stage of the sale", "From just listed to sold."),
   text("A new status should take seconds to show. Keep riders in the trunk, flyers at the curb and your lockbox looked after."),
   grid(["stock", "rider", "lbb", "hanger", "brochure", "bag"]), code(), cta("Shop accessories", "pages/accessories")]),
 "welcome-4": ("Your 10% off is still here", "Use WELCOME10 before your next listing.", [
   hero("A quick reminder", "Your welcome offer is waiting", "10% off your first order."),
   text("Got a listing coming up? Order your signs and supplies now with WELCOME10, so they're on hand when you need them."),
   code(), grid(["yard", "bundle"]), cta("Use my 10% off", SIGNS), proof()]),
 "new-year-signs": ("New year, new signs", "Get your real estate business off to a great start.", [
   banner("Custom real estate signs", CUSTOM),
   hero("Ready for the new year", "Start the year with signs that sell you", "Print now and get your business off to a great start."),
   text("A new year is a clean slate. Replace faded signs, refresh your branding and have everything ready for your first listing of the year."),
   cta("Get your signs printed", CUSTOM), grid(["yard", "acm", "frame", "bundle"]),
   text("<b>New year sign check:</b><br>&#10003; Current name, number and brokerage<br>&#10003; Frames that stand straight<br>&#10003; A-frames for open houses<br>&#10003; Riders for every status"),
   cta("Order your new signs", SIGNS), proof()]),
 "agent-toolkit": ("Are you stocked for your next listing?", "Lock Box Buddy, riders, custom signs and more.", [
   hero("The agent toolkit", "Stocked for success", "Every tool you reach for, before you need it."),
   text("Don't go hunting for a rider the morning of an open house. Run through your kit and fill the gaps."),
   grid(["lbb", "rider", "yard", "aframe", "stock", "hanger", "brochure", "bag"]), cta("Stock your toolkit", "pages/accessories"), proof()]),
}

if __name__ == "__main__":
    out = pathlib.Path(__file__).parent / "html"
    out.mkdir(exist_ok=True)
    for name, (subject, preview, blocks) in EMAILS.items():
        (out / f"{name}.html").write_text(page(preview, blocks))
        print(f"{name}: {subject!r}")
