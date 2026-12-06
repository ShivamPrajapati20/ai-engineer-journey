"""Task 2: my own work (RVO Steel). Check a mill test report (MTR) against a spec.

The model reasons in <reasoning>, which the user NEVER sees; the code shows only <answer>.
    python labs/d33-cot/mtr_check.py
"""
import re

from client import MODEL, client

SPEC = """ASTM A240 Type 304 stainless (weight %):
C max 0.07 | Mn max 2.00 | P max 0.045 | S max 0.030 | Si max 0.75 | Cr 17.5-19.5 | Ni 8.0-10.5 | N max 0.10"""

MTRS = {
    "Heat 7H3381": "C 0.045, Mn 1.62, P 0.031, S 0.002, Si 0.41, Cr 18.21, Ni 8.05, N 0.071",
    "Heat 9K1204": "C 0.052, Mn 1.80, P 0.029, S 0.001, Si 0.38, Cr 17.32, Ni 8.11, N 0.064",
    "Heat 2B5570": "C 0.071, Mn 1.21, P 0.033, S 0.004, Si 0.52, Cr 18.40, Ni 10.62, N 0.050",
}
SYSTEM = (
    "You check steel mill test reports against a spec.\n"
    "First, inside <reasoning> tags, compare every element to its limit, one line each.\n"
    "Then inside <answer> tags give exactly: PASS, or FAIL: <element> <value> (limit <limit>) for each failure."
)

for heat, values in MTRS.items():
    resp = client.messages.create(
        model=MODEL, max_tokens=2000, system=SYSTEM, thinking={"type": "disabled"},
        messages=[{"role": "user", "content": f"<spec>\n{SPEC}\n</spec>\n<mtr heat=\"{heat}\">\n{values}\n</mtr>"}],
    )
    text = "".join(b.text for b in resp.content if b.type == "text")
    reasoning = re.search(r"<reasoning>(.*?)</reasoning>", text, re.S)
    answer = re.search(r"<answer>(.*?)</answer>", text, re.S)
    print(f"{heat}: {answer.group(1).strip() if answer else 'NO ANSWER TAG'}")          # what the user sees
    print(f"   (hidden reasoning: {len(reasoning.group(1).splitlines()) if reasoning else 0} lines, kept in logs)")
