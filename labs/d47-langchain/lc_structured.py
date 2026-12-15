"""Task 3a: Day 32's invoice extraction, LangChain-style. Tries both structured-output methods.

    pip install langchain langchain-anthropic
    python labs/d47-langchain/lc_structured.py
"""
from datetime import date
from decimal import Decimal

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field

from client import MODEL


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


INVOICES = [
    "INVOICE #A-1000\nFrom: Bluebird Office Supply\nDate: January 03, 2026\n- Printer paper box x2 @ 24.50\n- Toner cartridge x1 @ 89.99\nTOTAL DUE: USD 138.99",
    "Harbor Coffee Roasters | inv A-1001 | issued 04/02/2026 (day/month/year)\nItems:\n- Printer paper box x3 @ 24.50\n- Toner cartridge x1 @ 90.99\nAmount owed 164.49 EUR",
    "Hi, this is Pinecrest Cleaning Co. Bill no. A-1002, dated 2026-03-05.\n- Printer paper box x4 @ 24.50\n- Toner cartridge x1 @ 91.99\nPlease pay INR 189.99 within 30 days. Thanks!",
    "Vendor=Lone Star Packaging;Number=A-1003;Date=04-06-2026 (month-day-year);Currency=USD\n- Printer paper box x2 @ 24.50\n- Toner cartridge x1 @ 92.99\nGrand total=141.99",
    "INVOICE #A-1004\nFrom: Northwind Paper\nDate: May 07, 2026\n- Printer paper box x3 @ 24.50\n- Toner cartridge x1 @ 93.99\nTOTAL DUE: EUR 167.49",
]

model = init_chat_model(f"anthropic:{MODEL}", max_tokens=2000)

for method in ("function_calling", "json_schema"):        # function_calling is LangChain's default
    extractor = model.with_structured_output(Invoice, method=method)
    ok, error = 0, None
    for text in INVOICES:
        try:
            inv = extractor.invoke(f"Extract the invoice.\n<invoice>\n{text}\n</invoice>")
            ok += isinstance(inv, Invoice)
        except Exception as exc:                            # keep going, report the first error
            error = error or f"{type(exc).__name__}: {str(exc)[:200]}"
    print(f"method={method:<17} parsed {ok}/{len(INVOICES)}" + (f"\n   first error: {error}" if error else ""))
