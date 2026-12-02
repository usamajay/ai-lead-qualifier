# Sends three sample leads to the workflow: one hot, one cold, one spam.
# Usage:
#   .\send_test_leads.ps1 -Url "http://localhost:5678/webhook/lead-intake" -MyEmail "you@gmail.com"
# Test leads use Gmail "+" aliases of your address so the AI replies land in your own inbox.

param(
  [Parameter(Mandatory = $true)][string]$Url,
  [Parameter(Mandatory = $true)][string]$MyEmail
)

$user, $domain = $MyEmail.Split('@')
$stamp = Get-Date -Format 'HHmmss'
function Alias($tag) { "$user+$tag$stamp@$domain" }

function Send-Lead($label, $lead) {
  Write-Host "-> $label" -ForegroundColor Cyan
  $body = $lead | ConvertTo-Json
  Invoke-RestMethod -Uri $Url -Method Post -Body $body -ContentType 'application/json' | Out-Host
  Start-Sleep -Seconds 3
}

Send-Lead 'HOT lead (contact + deal + Slack alert + reply)' @{
  name    = 'Sarah Collins'
  email   = (Alias 'sarah')
  company = 'BrightHire Recruitment'
  phone   = '+44 20 7946 0000'
  message = 'Hi, I run operations at a recruitment agency. We get about 40 enquiries a day from our website, inbox and WhatsApp and someone copies them into HubSpot by hand. We want this automated and need it live before January. Budget is around GBP 2,000. Can we talk this week?'
}

Send-Lead 'COLD lead (contact + reply, no deal)' @{
  name    = 'Tom Reed'
  email   = (Alias 'tom')
  message = 'Just browsing. What kind of automation do you do?'
}

Send-Lead 'SPAM (stops, nothing created)' @{
  name    = 'SEO Expert'
  email   = (Alias 'seo')
  message = 'Dear Sir, we can get your website on page 1 of Google guaranteed! Reply for our cheap SEO packages.'
}

Write-Host 'Done. Check n8n executions, HubSpot contacts/deals, Slack and your inbox.' -ForegroundColor Green
