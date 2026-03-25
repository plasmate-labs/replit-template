#!/usr/bin/env python3
"""
Plasmate Demo - The browser engine for AI agents
Try it: change the URL below and hit Run!
"""
import subprocess
import json
import sys

# Change this URL to any website you want to analyze
URL = "https://news.ycombinator.com"

print("=" * 60)
print("  Plasmate - The Browser Engine for AI Agents")
print("  HTML in. Semantic Object Model out.")
print("=" * 60)
print()
print(f"Fetching: {URL}")
print()

# Fetch the page with Plasmate
result = subprocess.run(
    ["plasmate", "fetch", URL],
    capture_output=True, text=True, timeout=30
)

if result.returncode != 0:
    print(f"Error: {result.stderr}")
    sys.exit(1)

# Parse the SOM output
som = json.loads(result.stdout)

print(f"Title: {som.get('title', 'N/A')}")
print(f"Language: {som.get('lang', 'N/A')}")
print(f"SOM Version: {som.get('som_version', 'N/A')}")
print()

# Show the page structure
regions = som.get('regions', [])
print(f"Found {len(regions)} content regions:")
print()

for region in regions:
    elements = region.get('elements', [])
    print(f"  [{region['role'].upper()}] - {len(elements)} elements")

    # Show first 3 elements
    for el in elements[:3]:
        role = el.get('role', '?')
        text = el.get('text', '')[:70]
        if text:
            print(f"    {role}: {text}")

    if len(elements) > 3:
        print(f"    ... and {len(elements) - 3} more")
    print()

# Compare with raw HTML
import urllib.request
html = urllib.request.urlopen(URL).read().decode('utf-8', errors='replace')
som_text = result.stdout

print("=" * 60)
print("  Comparison")
print("=" * 60)
print(f"  Raw HTML:      {len(html):>10,} bytes")
print(f"  Plasmate SOM:  {len(som_text):>10,} bytes")
print(f"  Compression:   {len(html) / max(len(som_text), 1):.1f}x smaller")
print()
print("Try changing the URL at the top and run again!")
print()
print("Learn more: https://plasmate.app")
print("GitHub: https://github.com/plasmate-labs/plasmate")
print("W3C: https://www.w3.org/community/web-content-browser-ai/")
