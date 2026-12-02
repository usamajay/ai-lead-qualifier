# AI Lead Qualifier for HubSpot (n8n + Gemini)

**Every inbound lead in HubSpot, qualified by AI, alerted in Slack and answered in under 10 seconds.**

[![Watch the 72-second explainer (with voiceover)](media/preview.jpg)](media/ai-lead-qualifier-demo.mp4)

▶️ [Watch the 72-second explainer (with voiceover)](media/ai-lead-qualifier-demo.mp4)

The typical B2B team takes hours, often days, to reply to a new enquiry, and most of those leads go cold. This n8n workflow fixes that:

1. **Captures** leads from a web form (webhook), and optionally a Gmail inbox
2. **Reads and scores** each lead with Google Gemini: name, company, need, budget, timeline, urgency, a 0–100 score, and a spam check
3. **De-duplicates** into HubSpot: creates or updates the contact by email, so there are no duplicate contacts
4. **Creates one deal per lead**: for qualified leads only, and never a second deal for a lead who already has one. A round-robin owner is assigned
5. **Alerts the rep in Slack** with the AI summary and a link to the deal
6. **Replies to the lead** within seconds with a personal AI-written email
7. **Measures speed-to-lead**: writes the response time back to HubSpot for reporting
8. **Alerts you in Slack** if any run fails

Spam and sales pitches are dropped before anything touches the CRM.

```
Web form ─┐                                                       ┌─ Check deals ─ Qualified & no deal? ─ Create deal ─ Slack alert
          ├─ Normalize ─ Gemini ─ Parse/route ─ Not spam? ─ Upsert contact ─┤
Gmail ────┘                                      └─ spam: stop         └─ AI auto-reply (SMTP) ─ Log speed-to-lead
```

### Tested results

| Test lead | AI score | Result in HubSpot | Reply sent | Response time |
|---|---|---|---|---|
| Recruitment agency, £2k budget, deadline | 90 / high | Contact + deal + owner + Slack alert | ✅ | ~6 s |
| "Just browsing" | 30 / low | Contact only, no deal | ✅ | ~5 s |
| SEO sales pitch | 0 / spam | Nothing created | — | — |
| Same lead, 3 more times | 65–90 | Same contact updated, no duplicate contact or deal | ✅ | ~5 s |

*Tested against a HubSpot demo account with fictional data.*

---

## What's in this repo

| Path | What it is |
|---|---|
| `workflows/ai-lead-qualifier.json` | The main n8n workflow (import this) |
| `workflows/error-alerts.json` | Posts to Slack when any run fails |
| `scripts/create_hubspot_properties.py` | Creates the 8 custom HubSpot properties and prints your owner and deal-stage IDs |
| `scripts/send_test_leads.ps1` | Windows: fires hot, cold and spam test leads |
| `scripts/send_test_leads.sh` | macOS/Linux: the same tests |
| `docs/demo-recording-script.md` | Shot list for a 2-minute demo video |
| `media/` | Animated explainer video and preview image |

## Stack

- **n8n** (self-hosted Community Edition in Docker, or n8n Cloud)
- **HubSpot** (works on the free CRM). Authenticates with a **Service Key**, HubSpot's replacement for legacy private apps
- **Google Gemini** (`gemini-3.5-flash-lite`, free tier) through n8n's native Gemini node
- **SMTP** for the reply (Gmail with an App Password works)
- **Slack** incoming webhook for alerts

---

## Setup (about 20 minutes)

### 1. Run n8n
```bash
docker volume create n8n_data
docker run -d --name n8n --restart unless-stopped -p 5678:5678 -v n8n_data:/home/node/.n8n docker.n8n.io/n8nio/n8n
```
Then open http://localhost:5678.

### 2. HubSpot service key
In HubSpot, go to **Development → Keys → Service keys → Create service key** and add these scopes:
`crm.objects.contacts.read`, `crm.objects.contacts.write`, `crm.objects.deals.read`, `crm.objects.deals.write`, `crm.objects.owners.read`.
To use the property script, also add `crm.schemas.contacts.read` and `crm.schemas.contacts.write`.

### 3. Create the custom properties
```bash
pip install requests
export HUBSPOT_TOKEN="<your service key>"
python scripts/create_hubspot_properties.py
```
This creates the *AI Lead Qualifier* properties (`ai_lead_score`, `ai_lead_summary`, `ai_urgency`, `ai_budget`, `ai_timeline`, `lead_source_channel`, `lead_received_at`, `speed_to_lead_seconds`). It also prints your **owner IDs** and **deal stage IDs**.

### 4. Credentials in n8n
| Credential type | Used by | Notes |
|---|---|---|
| **HubSpot App Token** | Upsert Contact, Check Existing Deals, Create Deal, Log Speed-to-Lead | Paste the service key |
| **Google Gemini (PaLM) API** | AI Qualify (Gemini) | Free key from aistudio.google.com |
| **SMTP** | Send AI Auto-Reply | Gmail: `smtp.gmail.com`, port 587, SSL/TLS off, 16-character App Password, **leave "Client Host Name" empty** |

### 5. Import and configure
1. Import `workflows/error-alerts.json` and `workflows/ai-lead-qualifier.json`.
2. **Parse & Route:** set `OWNER_IDS` and, if you like, `SCORE_THRESHOLD`, `DEAL_PIPELINE` and `DEAL_STAGE`.
3. **Config:** set `portal_id`, `hubspot_ui_domain` (for example `app-na2.hubspot.com`) and `slack_webhook_url`.
4. **Send AI Auto-Reply:** set the From name and address, and the signature.
5. **Error Alerts to Slack:** paste the Slack webhook URL, then publish this workflow.
6. In the main workflow's **Settings → Error workflow**, choose *Error Alerts to Slack*. Then publish the main workflow.

### 6. Test
```powershell
.\scripts\send_test_leads.ps1 -Url "http://localhost:5678/webhook/lead-intake" -MyEmail "you@gmail.com"
```
The test leads use Gmail `+` aliases of your own address, so the AI replies land in your own inbox.

---

## Lessons from building it

- **HubSpot batch upsert doesn't return association counts.** Checking `hs_num_associated_open_deals` from the upsert response always reads 0, so repeat leads created duplicate deals. The fix was a separate `GET contact?associations=deals` call before deciding to create a deal.
- **Legacy HubSpot private apps can't be created on new accounts.** Service keys work with n8n's *HubSpot App Token* credential.
- **Gmail SMTP "Connection closed unexpectedly"** was caused by a space in the SMTP *Client Host Name* field. That value is sent in the EHLO greeting, and Gmail drops invalid hostnames.
- **Gemini models get retired.** Keep the model ID easy to change in one node.

## Customising
- **Scoring rules:** edit the system message in *AI Qualify (Gemini)*. You can add your ideal customer profile, target countries or a minimum budget.
- **More channels:** WhatsApp Business, Facebook Lead Ads, Typeform or Calendly can feed *Normalize Lead*. Map their fields to the same shape.
- **Reporting:** in HubSpot, build a report on the average `speed_to_lead_seconds` by `lead_source_channel`, and on `ai_lead_score` against closed-won deals.

---

Built by **Usama Jamil**: HubSpot Specialist & n8n automation developer.
Want this set up for your business? [LinkedIn](https://linkedin.com/in/usamajay) · [Portfolio](https://usamajay.vercel.app)
