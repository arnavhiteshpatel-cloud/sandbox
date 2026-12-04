"""Run one conversation through the guidance pipeline and print events (developer tool)."""
import json, sys, time
from ananta.search.core import Library, Retriever
from ananta.llm.client import LLM, LLMConfig
from ananta.guide.pipeline import Guide, GuideOptions

msg = sys.argv[1] if len(sys.argv) > 1 else ("My closest friend of 12 years, Rohan, borrowed 4 lakh rupees from me for his "
      "father's surgery. Last week I found out there was no surgery - he used it to pay off gambling debts, and he "
      "told our other friends I was the one who abandoned him. I feel stupid and furious. Part of me wants to expose "
      "him to everyone. Should I forgive him?")
model = sys.argv[2] if len(sys.argv) > 2 else "qwen3:8b"
lib = Library()
g = Guide(lib, Retriever(lib), LLM(LLMConfig(model=model, num_ctx=12288)))
t = time.time()
for ev in g.respond([{"role": "user", "content": msg}], opts=GuideOptions(max_sources=6)):
    if ev["type"] == "delta":
        print(ev["text"], end="", flush=True)
    elif ev["type"] == "final":
        print("\n\n=== FINAL ===\n" + ev["text"])
        print("\n=== CITATIONS ===")
        for c in ev["citations"]:
            print(c["n"], c["label"], "|", c["edition_title"])
        print("\n=== VERIFICATION ===", json.dumps(ev["verification"], ensure_ascii=False))
        print("=== ANALYSIS ===", json.dumps(ev["analysis"], ensure_ascii=False)[:2500])
        print("=== TIMING ===", ev["timing"])
    else:
        print(f"\n[{ev['type']}] " + json.dumps({k: v for k, v in ev.items() if k not in ('type', 'items')}, ensure_ascii=False)[:300]
              + (f" sources={[ (c['n'], c['label']) for c in ev['items']]}" if ev['type'] == 'sources' else ''), flush=True)
print(f"\n[total {time.time()-t:.0f}s]")
