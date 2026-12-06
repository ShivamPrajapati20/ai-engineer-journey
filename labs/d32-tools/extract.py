"""Task 1: force a schema. 20 invoice texts -> Pydantic Invoice, zero parse failures.

    python labs/d32-tools/extract.py
"""
import json
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

from client import MODEL, OUT, client


class LineItem(BaseModel):
    description: str
    quantity: int
    unit_price: Decimal


class Invoice(BaseModel):
    vendor: str
    invoice_number: str
    invoice_date: date = Field(description="ISO date, YYYY-MM-DD")
    currency: str = Field(description="ISO 4217 code, e.g. USD")
    line_items: list[LineItem]
    total: Decimal


# 20 fictional invoices written in different styles (capstone domain: SMB finance)
VENDORS = ["Bluebird Office Supply", "Harbor Coffee Roasters", "Pinecrest Cleaning Co",
           "Lone Star Packaging", "Northwind Paper"]
STYLES = [
    "INVOICE #{n}\nFrom: {v}\nDate: {d:%B %d, %Y}\n{items}\nTOTAL DUE: {c} {t}",
    "{v} | inv {n} | issued {d:%d/%m/%Y} (day/month/year)\nItems:\n{items}\nAmount owed {t} {c}",
    "Hi, this is {v}. Bill no. {n}, dated {d:%Y-%m-%d}.\n{items}\nPlease pay {c} {t} within 30 days. Thanks!",
    "Vendor={v};Number={n};Date={d:%m-%d-%Y} (month-day-year);Currency={c}\n{items}\nGrand total={t}",
]
CASES = []
for i in range(20):
    v = VENDORS[i % 5]
    d = date(2026, 1 + i % 12, 3 + i)
    c = ["USD", "EUR", "INR", "USD"][i % 4]
    items = [("Printer paper box", 2 + i % 3, Decimal("24.50")), ("Toner cartridge", 1, Decimal("89.99") + i)]
    t = sum(q * p for _, q, p in items)
    lines = "\n".join(f"- {desc} x{q} @ {p}" for desc, q, p in items)
    text = STYLES[i % 4].format(n=f"A-{1000 + i}", v=v, d=d, items=lines, c=c, t=t)
    CASES.append((text, {"vendor": v, "invoice_number": f"A-{1000 + i}", "invoice_date": d, "currency": c, "total": t}))

parsed_ok = correct = 0
rows = []
for text, truth in CASES:
    try:
        resp = client.messages.parse(
            model=MODEL, max_tokens=600, output_format=Invoice,
            messages=[{"role": "user", "content": f"Extract the invoice.\n<invoice>\n{text}\n</invoice>"}],
        )
        inv: Invoice = resp.parsed_output
        parsed_ok += 1
        got = inv.model_dump()
        got["vendor"] = got["vendor"].rstrip(".")      # "Co." vs "Co" is the same vendor
        right = all(got[k] == v for k, v in truth.items())
        correct += right
        rows.append({"input": text, "parsed": json.loads(inv.model_dump_json()), "all_fields_right": right})
    except Exception as exc:          # a parse failure would land here
        rows.append({"input": text, "error": repr(exc)})

print(f"Parsed into Invoice: {parsed_ok}/20")
print(f"All key fields right (vendor, number, date, currency, total): {correct}/20")
(OUT / "extract_results.json").write_text(json.dumps(rows, indent=2, default=str), encoding="utf-8")
print("Saved extract_results.json")
