# 2-Minute Demo Video: Shot List

**Goal:** a viewer sees a lead go from form submission to HubSpot, Slack and an email reply in under a minute.
**Tools:** OBS or Loom (screen only is fine; voice-over or captions).
**Before recording:** clear old test contacts, open these tabs: n8n workflow canvas, HubSpot contacts list, Slack channel, Gmail inbox, and a simple form page (or a terminal with `send_test_leads.sh`).

| Time | On screen | Say / caption |
|---|---|---|
| 0:00–0:10 | Title card or HubSpot dashboard | "Most B2B teams take hours to reply to a new lead. This replies in under a minute, and qualifies it with AI." |
| 0:10–0:25 | n8n canvas, slowly pan left to right | "A lead comes in from your website or inbox, AI reads and scores it, HubSpot is updated without duplicates, the right rep gets alerted, and the lead gets a personal reply." |
| 0:25–0:40 | Run the PowerShell test script or fill in the form as "Sarah, recruitment agency, £2k budget" and submit | "Here's a real-looking enquiry." |
| 0:40–0:55 | n8n execution turning green node by node | "It runs in a few seconds." |
| 0:55–1:15 | HubSpot contact: AI score 85, summary, urgency, owner. Then the deal | "Contact created, scored 85, need and budget summarised, deal created and assigned." |
| 1:15–1:25 | Slack #leads alert with score, need and deal link | "The rep is notified with everything they need." |
| 1:25–1:40 | Gmail: the AI reply received | "And Sarah already has a personal reply, 40 seconds after she hit submit." |
| 1:40–1:50 | Send the spam message, show it stopped in n8n | "Spam and sales pitches never touch your CRM." |
| 1:50–2:00 | HubSpot report: speed_to_lead_seconds | "Every response time is tracked, so you can prove it works. Want this for your business? Link below." |

**After recording**
- Upload to YouTube (unlisted) or Loom, and add the link to the README, your Upwork portfolio and your LinkedIn Featured section.
- Take 3 screenshots for the Upwork Project Catalog gallery: the n8n canvas, the HubSpot contact with AI fields, and the Slack alert next to the email reply.
