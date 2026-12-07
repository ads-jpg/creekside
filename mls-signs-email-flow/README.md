# MLS Signs: "Protect Your Brand" lead nurture flow (Klaviyo)

A 6-email, 14-day flow for **brokerage owners and managers** who have shown
interest in the MLS Signs Sign Panel Program
(https://mlssigns.com/pages/protect-your-brand).

## Flow setup in Klaviyo

**Trigger:** "Added to List" on a list such as `Protect Your Brand – Leads`
(fed by the landing page form), or a metric trigger if leads come in as an event.

**Flow filters** (apply to the whole flow, so leads drop out once they convert):
- `Placed Order zero times since starting this flow` (or whatever signup or
  enrollment event the program fires)
- Optional: `Is not in list: Sign Panel Program – Customers`

| # | File | Send | Subject line | Preview text | Goal |
|---|------|------|--------------|--------------|------|
| 1 | `01-welcome.html` | Immediately | Your brokerage's signs, on brand | Here's how the Sign Panel Program works, plus the fastest way to get started. | Welcome; set expectations; first CTA |
| 2 | `02-the-problem.html` | Day 2 | Why your yard signs don't match | Fifty agents, fifty slightly different signs. Here's why it happens. | Name the pain (brand drift) |
| 3 | `03-how-it-works.html` | Day 4 | Approve once. Agents handle the rest. | Three steps from approved design to signs in the yard. | Explain the program mechanics |
| 4 | `04-for-your-agents.html` | Day 7 | Your agents will thank you | Ordering a sign shouldn't take a design degree. | Agent ease-of-ordering benefit |
| 5 | `05-scale.html` | Day 10 | Growing? Your brand shouldn't get messier | Adding agents or offices? Your brand shouldn't get harder to manage. | Scalability + objection handling |
| 6 | `06-last-call.html` | Day 14 | Should I close your file? | One quick question before I stop emailing you about this. | Breakup; prompt a reply |

Delays are counted from the previous email: 0 → +2d → +2d → +3d → +3d → +4d.

**Optional branch after Email 3:** a conditional split on
`Clicked Email (any of emails 1-3)`. Clickers can get a sales-team notification
(internal email or webhook) so someone follows up personally, while the rest
continue the sequence.

## Importing the templates

1. Klaviyo → **Content → Templates → Create Template → Import → Paste HTML**
   (or "Code your own"). Paste in the contents of each file.
2. In the flow, add an Email action and pick the saved template.
3. Set the subject and preview text from the table above. The preheader is also
   hard-coded in each template's hidden div, so keep them in sync if you edit.

## Before going live: things to fill in or confirm

I could not reach mlssigns.com from the build environment, so the copy only
uses what is publicly known about the program (built for franchise and
independent brokerages; brand consistency, simpler agent ordering and
scalability). Search the files for `[CONFIRM` and `[ANSWER]`:

- **Email 3, step 1:** how setup actually works.
- **Email 5:** that brand updates roll out centrally, plus the three FAQ answers
  (minimum size, who pays, setup time). Delete any FAQ you don't want to answer.
- **Logo:** each header uses `mls-signs-logo.png` (in this folder). Upload it to
  Klaviyo (Content → Images), copy its URL, and replace `src="mls-signs-logo.png"`
  in each template, or the logo will show as broken.
- **Brand colors:** taken from the MLS Signs logo and site: navy `#002d85`
  (headlines), bright blue `#0075fd` (accents), button blue `#004fc6` (buttons
  and the contact strip).
- **Contact strip:** 954-408-2650, info@MLSsigns.com and "TrustScore 4.9 · 3,000+
  Trustpilot reviews" come from mlssigns.com. Update them if they change.
- **CTA links:** every button goes to the program page with UTM tags
  (`utm_campaign=protect_your_brand_flow`, `utm_content=e1_cta` etc.). Swap in a
  booking link (Calendly etc.) on emails 5 and 6 if sales prefers calls.
- **Sender:** signed "The MLS Signs Team". A named person (e.g. a brokerage
  program manager) usually gets better replies, especially on Email 6.

## Klaviyo tags used

- `{{ first_name|default:'there' }}`: greeting with a fallback
- `{{ organization.name }}` / `{{ organization.full_address }}`: footer (CAN-SPAM)
- `{% unsubscribe_url %}`: required unsubscribe link

Templates are table-based with inline styles, a 600px container, a mobile
breakpoint at 620px, and VML button fallbacks for Outlook.
