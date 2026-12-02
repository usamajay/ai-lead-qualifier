#!/usr/bin/env bash
# Sends three sample leads to the workflow: one hot, one cold, one spam.
# Usage:  ./send_test_leads.sh http://localhost:5678/webhook/lead-intake you@gmail.com
# (production URL once the workflow is published, or the /webhook-test/ URL
#  while the n8n editor is listening for a test event)

URL="${1:?Pass your n8n webhook URL as the first argument}"
# Your own Gmail address. Test leads use Gmail "+" aliases of it
# (you+sarah@gmail.com) so the AI auto-replies land in YOUR inbox for the demo.
MY_EMAIL="${2:?Pass your own Gmail address as the second argument}"
USER_PART="${MY_EMAIL%@*}"; DOMAIN="${MY_EMAIL#*@}"
alias_of () { echo "${USER_PART}+$1@${DOMAIN}"; }

send () {
  echo "-> $1"
  curl -s -X POST "$URL" -H "Content-Type: application/json" -d "$2"
  echo; sleep 3
}

send "HOT lead (contact + deal + Slack alert + reply)" '{
  "name": "Sarah Collins",
  "email": "'"$(alias_of sarah)"'",
  "company": "BrightHire Recruitment",
  "phone": "+44 20 7946 0000",
  "message": "Hi, I run operations at a recruitment agency. We get about 40 enquiries a day from our website, inbox and WhatsApp and someone copies them into HubSpot by hand. We want this automated and need it live before January. Budget is around £2,000. Can we talk this week?"
}'

send "COLD lead (contact + reply, no deal)" '{
  "name": "Tom Reed",
  "email": "'"$(alias_of tom)"'",
  "message": "Just browsing. What kind of automation do you do?"
}'

send "SPAM (should stop, nothing created)" '{
  "name": "SEO Expert",
  "email": "'"$(alias_of seo)"'",
  "message": "Dear Sir, we can get your website on page 1 of Google guaranteed! Reply for our cheap SEO packages."
}'

echo "Done. Check n8n executions, HubSpot contacts/deals and Slack."
