#!/usr/bin/env python3
"""Fail if the Lambda source tested by CI differs from CloudFormation's inline code."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
template_path = ROOT / "infrastructure" / "cineverse-v2.yaml"
source_path = ROOT / "backend" / "lambda_function.py"

lines = template_path.read_text(encoding="utf-8").splitlines()
try:
    marker = next(i for i, line in enumerate(lines) if line.strip() == "ZipFile: |")
except StopIteration:
    print("CloudFormation Lambda ZipFile block was not found.", file=sys.stderr)
    raise SystemExit(1)

end = marker + 1
while end < len(lines) and (lines[end].startswith("          ") or not lines[end].strip()):
    end += 1

embedded_lines = [
    line[10:] if line.startswith("          ") else ""
    for line in lines[marker + 1:end]
]
embedded = "\n".join(embedded_lines).rstrip()
source = source_path.read_text(encoding="utf-8").rstrip()

if "      Handler: index.lambda_handler" not in template_path.read_text(encoding="utf-8"):
    print("CloudFormation Handler must target index.lambda_handler.", file=sys.stderr)
    raise SystemExit(1)

if embedded != source:
    print("CloudFormation inline Lambda code is out of sync with backend/lambda_function.py.", file=sys.stderr)
    raise SystemExit(1)

print(f"Lambda source is synchronized ({len(source.splitlines())} lines).")
