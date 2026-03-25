#!/usr/bin/env python3
"""
Batch Demo - Fetch multiple URLs and compare HTML vs SOM sizes.
Shows how Plasmate handles different types of websites.
"""
import subprocess
import json
import sys
import urllib.request

URLS = [
    "https://news.ycombinator.com",
    "https://en.wikipedia.org/wiki/Web_browser",
    "https://www.python.org",
    "https://github.com/nicbarker/clay",
    "https://www.bbc.com/news",
]

print("=" * 72)
print("  Plasmate Batch Demo - Multiple URLs")
print("=" * 72)
print()

results = []

for i, url in enumerate(URLS, 1):
    print(f"[{i}/{len(URLS)}] Fetching: {url}")

    # Get raw HTML size
    try:
        html = urllib.request.urlopen(url, timeout=15).read()
        html_size = len(html)
    except Exception as e:
        print(f"  ⚠ Could not fetch HTML: {e}")
        html_size = 0

    # Get SOM via Plasmate
    try:
        result = subprocess.run(
            ["plasmate", "fetch", url],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0:
            print(f"  ⚠ Plasmate error: {result.stderr.strip()}")
            continue

        som_text = result.stdout
        som = json.loads(som_text)
        som_size = len(som_text)
        regions = len(som.get('regions', []))
        elements = sum(len(r.get('elements', [])) for r in som.get('regions', []))
        title = som.get('title', 'N/A')[:40]

        ratio = html_size / max(som_size, 1)
        results.append({
            'url': url,
            'title': title,
            'html_size': html_size,
            'som_size': som_size,
            'ratio': ratio,
            'regions': regions,
            'elements': elements,
        })
        print(f"  ✓ {title} ({ratio:.1f}x compression)")

    except Exception as e:
        print(f"  ⚠ Error: {e}")

print()
print("=" * 72)
print(f"  {'Site':<30} {'HTML':>10} {'SOM':>10} {'Ratio':>8} {'Regions':>8}")
print("-" * 72)

for r in results:
    domain = r['url'].split('//')[1].split('/')[0][:28]
    print(
        f"  {domain:<30}"
        f" {r['html_size']:>9,}"
        f" {r['som_size']:>9,}"
        f" {r['ratio']:>7.1f}x"
        f" {r['regions']:>7}"
    )

print("-" * 72)

if results:
    avg_ratio = sum(r['ratio'] for r in results) / len(results)
    total_html = sum(r['html_size'] for r in results)
    total_som = sum(r['som_size'] for r in results)
    print(
        f"  {'TOTAL':<30}"
        f" {total_html:>9,}"
        f" {total_som:>9,}"
        f" {total_html / max(total_som, 1):>7.1f}x"
    )
    print()
    print(f"  Average compression ratio: {avg_ratio:.1f}x")

print()
print("Learn more: https://plasmate.app")
print("GitHub: https://github.com/plasmate-labs/plasmate")
