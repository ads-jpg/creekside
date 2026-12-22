#!/usr/bin/env python3
"""Builds the MLS Signs emails into ./html. Product picks come from the Klaviyo catalog
(last synced 2026-05-11) and still need checking against the live mlssigns.com catalog."""
import pathlib
from html import escape

BLUE, RED, DARK, GRAY, LIGHT, BG = "#013ba7", "#e11e1c", "#343a40", "#6c757d", "#b5cfff", "#dae0e5"
FONT = "Arial,'Helvetica Neue',Helvetica,sans-serif"
LOGO = "https://d3k81ch9hvuctc.cloudfront.net/company/Tg2YZs/images/ad8e679a-3dfc-4cb3-b9e8-08f15f0f9128.png"
IMG = "https://d2tl9ctlpnidkn.cloudfront.net/mlssignso/images/product/"
SITE = "https://www.mlssigns.com/"

# key: (name, slug, image file, blurb)
P = {
 "yard": ("Custom Yard Signs", "custom-yard-signs", "yard-sign_1_GIF.gif", "Your name and brand, front and center."),
 "frame": ('18" x 24" Angle Iron Frame', "18-x-24-angle-iron-frame-w-two-rider-slots", "bmp_400x400_10271524202509.bmp", "Two rider slots, ready for status updates."),
 "aframe": ("Custom A-Frames", "18-x24-plastic-a-frame-(black)-353", "F-853W_18x24_07280621202511.jpg", "Point open house traffic your way."),
 "lbb": ("Lock Box Buddy&reg;", "lock-box-buddy", "LBB-101-JPG_400x400_07130814202510.jpg", "A must-have companion for your lockbox."),
 "rider": ("Open House Rider", "open-house-rider", "MASTER-4_RIDERS-OPEN_HOUSE_GIF_400X400.gif", "Tell the street when to stop by."),
 "sold": ("Sold Rider", "sold-rider", "MASTER-4_RIDERS-SOLD_PNG_400X400_GIF.gif", "Show the neighborhood you close."),
 "folders": ("Listing Folders", "listing-folders", "bmp_400x400_11081024202509.bmp", "Walk into the appointment prepared."),
 "bag": ("Sign Bag", "sign-bag", "SB-1824_w_signs_v2_400x400.jpg", "Keep signs protected in your trunk."),
}

def row(inner, pad="0 32px 20px", bg="#ffffff", align="center"):
    return f'<tr><td align="{align}" bgcolor="{bg}" style="background:{bg};padding:{pad};font-family:{FONT};color:{DARK};font-size:16px;line-height:1.55">{inner}</td></tr>'

def button(text, url, color=RED):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center"><tr><td bgcolor="{color}" style="border-radius:6px">'
            f'<a href="{url}" style="display:inline-block;padding:15px 38px;font-family:{FONT};font-size:16px;font-weight:bold;color:#ffffff;text-decoration:none">{text}</a></td></tr></table>')

def hero(kicker, headline, sub):
    return row(f'<div style="font-size:13px;letter-spacing:2px;text-transform:uppercase;color:{LIGHT};font-weight:bold">{kicker}</div>'
               f'<h1 style="margin:12px 0;font-size:34px;line-height:1.15;color:#ffffff">{headline}</h1>'
               f'<div style="color:#ffffff;font-size:17px">{sub}</div>', "40px 32px", BLUE)

def text(t): return row(f"<div>{t}</div>", "26px 32px 18px")

def code():
    return row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="border:2px dashed {BLUE};border-radius:8px;padding:16px;font-family:{FONT};color:{DARK}">'
               f'Take 10% off your first order with code<br><span style="font-size:28px;font-weight:bold;letter-spacing:3px;color:{BLUE}">WELCOME10</span></td></tr></table>')

def grid(keys):
    out = []
    for i in range(0, len(keys), 2):
        cells = ""
        for k in keys[i:i+2]:
            name, slug, img, blurb = P[k]
            url, alt = SITE + slug, escape(name.replace("&reg;", ""), quote=True)
            cells += (f'<td class="col" width="50%" valign="top" align="center" style="padding:10px;font-family:{FONT}">'
                      f'<a href="{url}"><img src="{IMG}{img}" width="240" alt="{alt}" style="display:block;width:100%;max-width:240px;height:auto;border:1px solid {BG};border-radius:8px"></a>'
                      f'<div style="font-weight:bold;font-size:16px;color:{DARK};padding-top:10px">{name}</div>'
                      f'<div style="font-size:14px;color:{GRAY};padding:2px 0 8px">{blurb}</div>'
                      f'<a href="{url}" style="font-size:14px;font-weight:bold;color:{BLUE}">Shop now &rarr;</a></td>')
        out.append(row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{cells}</tr></table>', "0 22px 8px"))
    return "".join(out)

def cta(label, url=SITE, note=""):
    return row(button(label, url) + (f'<div style="font-size:13px;color:{GRAY};padding-top:12px">{note}</div>' if note else ""), "14px 32px 32px")

def page(preheader, blocks):
    logo = row(f'<a href="{SITE}"><img src="{LOGO}" width="200" alt="MLS Signs" style="display:block;width:200px;height:auto"></a>', "24px")
    foot = row(f'<a href="https://www.instagram.com/mlssigns" style="color:{LIGHT}">Instagram</a> &nbsp;|&nbsp; <a href="https://www.facebook.com/profile.php?id=61576733397757" style="color:{LIGHT}">Facebook</a><br><br>'
               '{{ organization.name }} {{ organization.full_address }}<br>'
               f'<a href="{{% unsubscribe_link %}}" style="color:{LIGHT}">Unsubscribe</a>', "26px 24px", DARK).replace(f"color:{DARK};font-size:16px", "color:#ffffff;font-size:12px")
    return ('<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<style>@media(max-width:480px){.col{display:block!important;width:100%!important;box-sizing:border-box}}</style></head>'
            f'<body style="margin:0;padding:0;background:{BG}"><div style="display:none;max-height:0;overflow:hidden">{preheader}</div>'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" bgcolor="{BG}"><tr><td align="center" style="padding:20px 8px">'
            '<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px">'
            + logo + "".join(blocks) + foot + "</table></td></tr></table></body></html>")

# file: (subject, preview text, blocks)
EMAILS = {
 "welcome-1": ("Welcome to MLS Signs. Here's 10% off", "Signs and supplies for your next listing.", [
   hero("Welcome to MLS Signs", "Everything your listing needs, in one place", "Yard signs, frames, riders and the tools behind them."),
   text("First impressions start at the curb. We help Realtors&reg;, brokers and property managers stand out with signs that look the part."),
   code(), cta("Shop now"), grid(["yard", "frame", "aframe", "lbb"]), cta("See all products")]),
 "welcome-2": ("Your sign is your first showing", "Buyers see it before they see the house.", [
   hero("Custom signs", "Your sign is your first showing", "Make it unmistakably yours."),
   text("Buyers see your sign before they see the front door. Put your name, number and brokerage on a yard sign or A-frame, then set it on a frame built for the job."),
   grid(["yard", "aframe", "frame", "bag"]), code(), cta("Design your sign", SITE + "custom-yard-signs")]),
 "welcome-3": ("The little things that keep a listing moving", "Riders, Lock Box Buddy and listing folders.", [
   hero("Agent essentials", "Be ready for every stage of the sale", "From first showing to sold."),
   text("A new status should take seconds to show. Keep riders in the trunk, a folder ready for the next appointment and your lockbox looked after."),
   grid(["rider", "sold", "lbb", "folders"]), code(), cta("Shop agent essentials")]),
 "welcome-4": ("Your 10% off is still here", "Use WELCOME10 before your next listing.", [
   hero("A quick reminder", "Your welcome offer is waiting", "10% off your first order."),
   text("Got a listing coming up? Order your signs and supplies now with WELCOME10, so they're on hand when you need them."),
   code(), grid(["yard", "frame"]), cta("Use my 10% off")]),
 "new-year-signs": ("New year, new signs", "Start the year with your brand looking sharp.", [
   hero("Ready for the new year", "Start the year with a sign that sells you", "Get your real estate business off to a great start."),
   text("A new year is a clean slate. Replace the faded signs, refresh your branding and have everything ready before your first listing of the year."),
   cta("Order your new signs", SITE + "custom-yard-signs"), grid(["yard", "frame", "aframe", "sold"]),
   text("<b>New year checklist:</b><br>&#10003; Yard signs with your current name, number and brokerage<br>&#10003; Frames that are straight and rust free<br>&#10003; A-frames for open house season<br>&#10003; Riders for every status"),
   cta("Get your signs printed", SITE + "custom-yard-signs")]),
 "agent-toolkit": ("Are you stocked for your next listing?", "Lock Box Buddy, riders, custom signs, folders and more.", [
   hero("The agent toolkit", "Stock up for success", "Every tool you reach for, before you need it."),
   text("The best agents don't scramble the morning of an open house. Run through your kit and fill the gaps."),
   grid(["lbb", "rider", "yard", "folders", "aframe", "bag"]), cta("Stock your toolkit")]),
}

if __name__ == "__main__":
    out = pathlib.Path(__file__).parent / "html"
    out.mkdir(exist_ok=True)
    for name, (subject, preview, blocks) in EMAILS.items():
        (out / f"{name}.html").write_text(page(preview, blocks))
        print(f"{name}: {subject!r}")
