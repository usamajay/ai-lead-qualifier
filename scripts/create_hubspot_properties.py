#!/usr/bin/env python3
"""
Creates the custom contact properties the AI Lead Qualifier writes to,
and prints your HubSpot owner IDs (for round-robin assignment).

Usage:
    pip install requests
    export HUBSPOT_TOKEN="<service key>"  # HubSpot service key (or legacy private app token)
    python create_hubspot_properties.py

Required scopes:
    crm.objects.contacts.read, crm.objects.contacts.write,
    crm.schemas.contacts.read, crm.schemas.contacts.write,
    crm.objects.owners.read
Safe to run more than once: existing properties are skipped.
"""
import os
import sys

import requests

TOKEN = os.environ.get("HUBSPOT_TOKEN")
if not TOKEN:
    sys.exit("Set HUBSPOT_TOKEN first (your HubSpot service key).")

BASE = "https://api.hubapi.com"
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}
GROUP = "ai_lead_qualifier"


def opts(*values):
    return [{"label": v.replace("_", " ").title(), "value": v, "displayOrder": i}
            for i, v in enumerate(values)]


PROPERTIES = [
    {"name": "ai_lead_score", "label": "AI Lead Score", "type": "number", "fieldType": "number",
     "description": "0-100 score from the AI Lead Qualifier"},
    {"name": "ai_lead_summary", "label": "AI Lead Summary", "type": "string", "fieldType": "textarea",
     "description": "What the lead needs + why it was scored this way"},
    {"name": "ai_urgency", "label": "AI Urgency", "type": "enumeration", "fieldType": "select",
     "options": opts("high", "medium", "low")},
    {"name": "ai_budget", "label": "AI Budget (stated)", "type": "string", "fieldType": "text"},
    {"name": "ai_timeline", "label": "AI Timeline (stated)", "type": "string", "fieldType": "text"},
    {"name": "lead_source_channel", "label": "Lead Source Channel", "type": "enumeration",
     "fieldType": "select", "options": opts("web_form", "email", "whatsapp")},
    {"name": "lead_received_at", "label": "Lead Received At", "type": "datetime", "fieldType": "date"},
    {"name": "speed_to_lead_seconds", "label": "Speed to Lead (seconds)", "type": "number",
     "fieldType": "number", "description": "Seconds from lead received to first reply sent"},
]


def ensure_group():
    r = requests.post(f"{BASE}/crm/v3/properties/contacts/groups", headers=HEADERS,
                      json={"name": GROUP, "label": "AI Lead Qualifier", "displayOrder": -1})
    if r.status_code in (200, 201):
        print(f"+ created property group '{GROUP}'")
    elif r.status_code == 409:
        print(f"= property group '{GROUP}' already exists")
    else:
        sys.exit(f"Could not create group: {r.status_code} {r.text}")


def ensure_property(prop):
    body = {**prop, "groupName": GROUP}
    r = requests.post(f"{BASE}/crm/v3/properties/contacts", headers=HEADERS, json=body)
    if r.status_code in (200, 201):
        print(f"+ created {prop['name']}")
    elif r.status_code == 409:
        print(f"= {prop['name']} already exists")
    else:
        print(f"! {prop['name']} failed: {r.status_code} {r.text}")


def print_owners():
    r = requests.get(f"{BASE}/crm/v3/owners", headers=HEADERS, params={"limit": 100})
    if r.status_code != 200:
        print(f"! could not list owners ({r.status_code}) - add crm.objects.owners.read scope")
        return
    print("\nOwner IDs (paste into OWNER_IDS in the 'Parse & Route' node):")
    for o in r.json().get("results", []):
        name = f"{o.get('firstName', '')} {o.get('lastName', '')}".strip() or o.get("email")
        print(f"  {o['id']:>12}  {name}  <{o.get('email')}>")


def print_pipeline_stages():
    r = requests.get(f"{BASE}/crm/v3/pipelines/deals", headers=HEADERS)
    if r.status_code != 200:
        return
    print("\nDeal pipelines and stage IDs (for DEAL_PIPELINE / DEAL_STAGE):")
    for p in r.json().get("results", []):
        print(f"  pipeline '{p['label']}': id={p['id']}")
        for s in p.get("stages", []):
            print(f"      stage '{s['label']}': id={s['id']}")


if __name__ == "__main__":
    ensure_group()
    for prop in PROPERTIES:
        ensure_property(prop)
    print_owners()
    print_pipeline_stages()
    print("\nDone.")
