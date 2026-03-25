#!/usr/bin/env python3
"""
Compare token counts between raw HTML and Plasmate SOM.
Uses tiktoken (OpenAI's tokenizer) to show the real savings.

Usage: python compare_tokens.py [URL]
"""
import subprocess
import json
import sys
import urllib.request

try:
    import tiktoken
except ImportError:
    print("Installing tiktoken...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "tiktoken", "-q"])
    import tiktoken

URL = sys.argv[1] if len(sys.argv) > 1 else "https://news.ycombinator.com"

print(f"Comparing tokens for: {URL}")
print()

# Fetch raw HTML
print("Fetching raw HTML...")
html = urllib.request.urlopen(URL).read().decode('utf-8', errors='replace')

# Fetch SOM via Plasmate
print("Fetching Plasmate SOM...")
result = subprocess.run(
    ["plasmate", "fetch", URL],
    capture_output=True, text=True, timeout=30
)

if result.returncode != 0:
    print(f"Error running Plasmate: {result.stderr}")
    sys.exit(1)

som_text = result.stdout

# Count tokens with different encodings
encodings = {
    "cl100k_base (GPT-4)": "cl100k_base",
    "o200k_base (GPT-4o)": "o200k_base",
}

print("=" * 65)
print(f"  {'Encoding':<25} {'HTML tokens':>12} {'SOM tokens':>12} {'Ratio':>8}")
print("=" * 65)

for name, enc_name in encodings.items():
    enc = tiktoken.get_encoding(enc_name)
    html_tokens = len(enc.encode(html))
    som_tokens = len(enc.encode(som_text))
    ratio = html_tokens / max(som_tokens, 1)
    print(f"  {name:<25} {html_tokens:>12,} {som_tokens:>12,} {ratio:>7.1f}x")

print("=" * 65)
print()
print(f"  Raw HTML size:     {len(html):>10,} bytes")
print(f"  Plasmate SOM size: {len(som_text):>10,} bytes")
print(f"  Byte ratio:        {len(html) / max(len(som_text), 1):>9.1f}x")
print()

# Parse and show structure summary
som = json.loads(som_text)
regions = som.get('regions', [])
total_elements = sum(len(r.get('elements', [])) for r in regions)
print(f"  SOM regions:       {len(regions):>10}")
print(f"  Total elements:    {total_elements:>10}")
print()
print("The SOM gives your AI agent the same information")
print(f"using ~{list(encodings.values())[0]} fewer tokens!")
