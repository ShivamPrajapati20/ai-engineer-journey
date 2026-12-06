"""Why did step-by-step replies come back empty? Print the raw response for one call."""
import json

from client import MODEL, client

q = ("An invoice has 3 items at $17.35 and 2 items at $129.90. A 5% discount applies to the subtotal, "
     "then 8.25% sales tax is added to the discounted amount. The customer already paid $150. "
     "How much is still owed, rounded to the cent?")
PROMPTS = {"B_step_by_step": ("Think step by step inside <reasoning> tags: write each calculation. "
                              "Then give only the final dollar amount inside <answer> tags, like <answer>123.45</answer>.")}
for label, extra in [("thinking disabled", {"thinking": {"type": "disabled"}}), ("thinking on", {})]:
    resp = client.messages.create(model=MODEL, max_tokens=4000, system=PROMPTS["B_step_by_step"],
                                  messages=[{"role": "user", "content": q}], **extra)
    blocks = [{k: (v[:200] if isinstance(v, str) else v) for k, v in b.model_dump(exclude_none=True).items()
               if k != "signature"} for b in resp.content]
    print(f"\n=== {label} ===")
    print("stop_reason:", resp.stop_reason, "| usage:", resp.usage.output_tokens, "output tokens")
    print(json.dumps(blocks, indent=2)[:1500])
