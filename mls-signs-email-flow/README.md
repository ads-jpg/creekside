# MLS Signs: "Protect Your Brand" lead nurture flow (Klaviyo)

A 6-email, 14-day flow for **brokerage owners and managers** who request info on the
MLS Signs Sign Panel Program, plus the landing-page form that starts it.

## What is already in the MLS Signs Klaviyo account (Tg2YZs)

| Item | Klaviyo name | ID |
|------|--------------|----|
| List (flow trigger) | Protect Your Brand – Leads (single opt-in) | `S9CgYr` |
| Logo image | mls-signs-logo-email | `417498797` |
| Template 1 | MLS Signs – Protect Your Brand – 01 Welcome | `SBCiTc` |
| Template 2 | MLS Signs – Protect Your Brand – 02 The Problem | `Ygkeys` |
| Template 3 | MLS Signs – Protect Your Brand – 03 How It Works | `VdSfNH` |
| Template 4 | MLS Signs – Protect Your Brand – 04 For Your Agents | `VLg45W` |
| Template 5 | MLS Signs – Protect Your Brand – 05 Scale | `WVESXN` |
| Template 6 | MLS Signs – Protect Your Brand – 06 Last Call | `VFCMJy` |

The account's existing **Email List** already triggers the discount welcome series, so
these leads go to their own list and never get the discount emails.

## Build the flow (Klaviyo UI, about 10 minutes)

Klaviyo's API can't create flows, so this step is manual.

1. **Flows → Create flow → Build your own.** Name it `Protect Your Brand – Lead Nurture`.
2. **Trigger:** List → `Protect Your Brand – Leads`.
3. **Flow filter:** add one so leads exit once they become customers, e.g.
   `Placed Order zero times since starting this flow` (or whatever event marks a signed
   brokerage).
4. Add the steps below. For each email, choose **Use template → Saved templates** and
   pick the matching template, then set the subject and preview text.

| # | Delay before | Template | Subject line | Preview text |
|---|--------------|----------|--------------|--------------|
| 1 | none (immediately) | 01 Welcome | Your brokerage's signs, on brand | Here's how the Sign Panel Program works, plus the fastest way to get started. |
| 2 | 2 days | 02 The Problem | Why your yard signs don't match | Fifty agents, fifty slightly different signs. Here's why it happens. |
| 3 | 2 days | 03 How It Works | Approve once. Agents handle the rest. | Three steps from approved design to signs in the yard. |
| 4 | 3 days | 04 For Your Agents | Your agents will thank you | Ordering a sign shouldn't take a design degree. |
| 5 | 3 days | 05 Scale | Growing? Your brand shouldn't get messier | Adding agents or offices? Your brand shouldn't get harder to manage. |
| 6 | 4 days | 06 Last Call | Should I close your file? | One quick question before I stop emailing you about this. |

5. Optional: after Email 1, add an internal notification (email to sales) so someone
   follows up personally, since Email 1 promises "someone from our team will reach out".
6. Send yourself a **preview/test** of each email, then switch the emails from Draft to
   Live and turn the flow on.

## Landing-page form

`landing-form/protect-your-brand-form.html` is a self-contained snippet (HTML, CSS, JS).
Paste the whole file into an HTML/embed block on the landing page.

- It posts to Klaviyo's public Client API with the public key `Tg2YZs` (no private key
  in the page) and subscribes the lead to list `S9CgYr`, which starts the flow.
- Profile data saved: first name, last name, email, organization (brokerage name), plus
  properties `brokerage_name`, `lead_notes`, `lead_source`, `landing_page` and any UTM /
  gclid / fbclid parameters from the URL.
- Email 1 greets by first name and mentions the brokerage name
  (`{{ person.organization }}`).
- Includes validation, a hidden spam trap, a success message, and fires a Meta Pixel
  `Lead` event and a `dataLayer` push (`mls_program_lead`) if those tags are on the page.
- Previews: `landing-form/preview-desktop.png`, `preview-mobile.png`, `preview-success.png`.
  (Previews use fallback fonts; the live page loads Bricolage Grotesque and Source Sans 3.)

**Test it once live:** submit the form with your own email, then check that the profile
appears in the `Protect Your Brand – Leads` list and Email 1 arrives.

## Files

- `01-…06-*.html`: the six templates (same HTML as in Klaviyo, logo hosted on Klaviyo's CDN)
- `previews/`: screenshots of each email
- `mls-signs-logo.png`: the logo file uploaded to Klaviyo
- `landing-form/`: the embeddable form and its previews

## Copy notes

- CTA buttons link to https://mlssigns.com/pages/protect-your-brand with
  `utm_campaign=protect_your_brand_flow` and `utm_content=e1_cta` … `e6_cta`.
- Brand colors: navy `#002d85`, bright blue `#0075fd`, button blue `#004fc6`.
- Program facts used (from the landing page): no obligation, pricing built around team
  size, MLS Signs handles portal and template setup.
- Signed "The MLS Signs Team". A named sender usually gets more replies, especially on
  Email 6.
