# Terms review: using Claude outputs in Ananta, and open-model licenses

**Date:** 2026-12-05 · **Team:** Local model research (Phase II, wave 0)

> **This is not legal advice.** It is an engineering team's reading of published terms, to decide what to build. Terms change; quotes below were copied from the pages as served on 2026-12-05. Ask a qualified lawyer before relying on this, and ask Anthropic directly where "prior authorization" is mentioned.

## 1. Which Anthropic documents apply

| Document | Effective date shown | Applies when | URL |
|---|---|---|---|
| Consumer Terms of Service | **Oct 8, 2025** | Individual Free/Pro/Max accounts, including Claude Code used under such an account | https://www.anthropic.com/legal/consumer-terms |
| Commercial Terms of Service | **Jun 17, 2025** | API keys and other offerings that reference them (Team/Enterprise/API) | https://www.anthropic.com/legal/commercial-terms |
| Usage Policy (AUP) | **Nov 12, 2026** | **Everyone.** It "applies to anyone who submits inputs to Anthropic's products or services"; the Commercial Terms incorporate it by reference (§M.9) | https://www.anthropic.com/legal/aup |

Which of the first two applies to this project depends on how Claude is accessed: a consumer subscription or an API key/organization plan. We do not know which. The Usage Policy applies either way.

## 2. Exact clauses

### 2.1 Ownership of outputs

- **Consumer Terms §4:** "As between you and Anthropic, and to the extent permitted by applicable law, you retain any right, title, and interest that you have in the Inputs you submit. Subject to your compliance with our Terms, we assign to you all of our right, title, and interest—if any—in Outputs."
- **Commercial Terms §B (Customer Content):** "Anthropic agrees that Customer (a) retains all rights to its Inputs, and (b) owns its Outputs. … Subject to Customer's compliance with these Terms, Anthropic hereby assigns to Customer its right, title and interest (if any) in and to Outputs. Anthropic may not train models on Customer Content from Services."

### 2.2 Competing products and AI-model development or training

- **Consumer Terms §3 (Use of our Services).** "You may not access or use, or help another person to access or use, our Services in the following ways: … To develop any products or services that compete with our Services, including to develop or train any artificial intelligence or machine learning algorithms or models or resell the Services."
- **Commercial Terms §D.4 (Use Restrictions).** "Customer may not and must not attempt to (a) access the Services to build a competing product or service, including to train competing AI models or resell the Services except as expressly approved by Anthropic; (b) reverse engineer or duplicate the Services; or (c) support any third party's attempt at any of the conduct restricted in this sentence."
- **Usage Policy, Universal Usage Standards, "Do Not Abuse Our Platform."** "This includes using our products or services to: … Use outputs to train an AI model (e.g., "model scraping" or "model distillation") without prior authorization from Anthropic".

### 2.3 Accuracy duties

- **Consumer Terms §4 ("Reliance on Outputs"):** "You should not rely on any Outputs or Actions without independently confirming their accuracy."
- **Commercial Terms §D.3:** "It is Customer's responsibility to evaluate whether Outputs are appropriate for Customer's use case, including where human review is appropriate, before using or sharing Outputs. Customer acknowledges, and must notify its Users, that factual assertions in Outputs should not be relied upon without independently checking their accuracy…"

### 2.4 Usage Policy clauses relevant to a counselling-adjacent app

- **AI disclosure.** "All consumer-facing chatbots or AI agents that communicate directly with external users must disclose to users that they are interacting with AI rather than a human. This disclosure must be provided at a minimum at the beginning of each chat session or in the product interface. The disclosure does not need to identify Anthropic, Claude, or the model used."
- **High-risk areas.** The "Medical" high-risk area "includes assessing, diagnosing, or treating a mental health condition". Such uses require a "qualified human-in-the-loop" and disclosure.
  - The policy separately lists, as *not* high-risk, "Explaining or helping an individual understand advice … that a qualified person has already given them" and "Internal drafting, research, summarization, or analysis that is not the ultimate High-risk AI Recommendation delivered."
- **Misinformation.** Prohibited uses include: "Create or disseminate false or misleading information related to medical, health, or science issues".

## 3. Conclusions

### (a) Using Claude to author curated knowledge content shipped inside a personal app

Content in scope: concept notes, interpretive notes with citations, and evaluation scenarios.

**Our reading: permitted, with conditions.**

- **Ownership.** Outputs are assigned to the user (Consumer §4) or owned by the customer (Commercial §B). Shipping them as text in an app is a use of owned material.
- **Not training.** Storing notes for retrieval and display, and using scenarios to *evaluate* models, is not "train[ing] an AI model". So the Usage Policy's distillation clause is not triggered, provided this content never becomes fine-tuning data (see (b)).
- **The residual question is "compete".**
  - Both terms bar using the Services to build products that "compete with our Services". Neither defines "compete".
  - A private, non-commercial spiritual-guidance companion that runs a local open model, and offers Claude itself as an opt-in backend, is in our view unlikely to be a competing product. But we cannot rule out a broader reading.
  - The Consumer Terms phrase "including to develop or train any artificial intelligence or machine learning algorithms or models" could be read broadly. Under that reading, even *evaluation sets used to select and tune prompts for another AI model* could count as "develop[ing]" a model.
  - If the app is ever distributed commercially, or the scenarios are used beyond evaluation, re-check this or ask Anthropic.
- **Conditions we must meet anyway:**
  1. **Human verification of every scriptural citation and translation** before it ships. Both terms require independent confirmation of accuracy (Consumer §4; Commercial §D.3). This also matches the project rule "never fabricate a verse, reference, translation".
  2. **Provenance tags** (`author: claude-assisted`, `reviewed_by`) on every Claude-authored note and scenario, so the content can be excluded from any future training set.
  3. When Claude powers the chat (the opt-in cloud mode), **disclose that it is AI** at the start of each session or in the interface (Usage Policy). The app's local mode should do the same as good practice.
  4. Do not position any part of the app as **assessing, diagnosing or treating a mental-health condition** (Usage Policy, high-risk "Medical"). The crisis path should route to human help, as it does now.

### (b) Fine-tuning or LoRA-training a local open model on Claude-generated conversations

**Our reading: not permitted without prior authorization from Anthropic.**

- **The Usage Policy applies to all users.** It prohibits: "Use outputs to train an AI model (e.g., "model scraping" or "model distillation") without prior authorization from Anthropic".
- **The account terms agree.**
  - **Consumer Terms:** "To develop any products or services that compete with our Services, including to develop or train any artificial intelligence or machine learning algorithms or models".
  - **Commercial Terms §D.4:** "…including to train competing AI models … except as expressly approved by Anthropic".
- **What this covers, and what it does not.**
  - Personal use is not exempted. Using Claude-generated **conversations**, **case files**, **judge scores or preference labels**, or Claude-written "ideal replies" as LoRA/SFT/DPO training data is "use outputs to train an AI model".
  - This is an inference: the same applies to the Claude-authored notes in (a) if they were ever turned into training pairs.
- **Permissible alternatives**, assuming each model's own license allows it (see §4):
  - training data written by humans;
  - data generated by **Apache-2.0 open models**, e.g. distilling Gemma 4 31B or Qwen4 outputs into a smaller Gemma or Qwen LoRA (Apache-2.0 places no restriction on using outputs);
  - asking Anthropic for written authorization.
- **Allowed now:** using Claude as an *evaluation judge* whose scores are only reported, not trained on.

## 4. Fine-tuning permission in the candidate open models' licenses

| Model | License (HF metadata, 2026-12-05) | Fine-tuning / derivatives | Extra terms | Source |
|---|---|---|---|---|
| Gemma 4 (12B, 26B-A4B, 31B) | Apache-2.0 | Permitted. Apache-2.0 §4 requires modified files to carry notices and keeps the license and NOTICE files | The older "Gemma Terms of Use" and Prohibited Use Policy apply only to the earlier models listed in their Appendix. That page says "For Gemma 4 terms, see the Gemma 4 license", which is plain Apache-2.0 | https://huggingface.co/google/gemma-4-26B-A4B-it ; https://gemma.ai/resources/apache-2/ ; https://gemma.ai/resources/terms/ |
| Qwen4-35B-A3B, Qwen3.6-35B-A3B, Qwen3.5 | Apache-2.0 | Permitted | Note: Qwen3.8-Flash-Next uses the Qwen Community License 1.0 (excluded in the Phase I table) | https://huggingface.co/Qwen/Qwen4-35B-A3B ; https://huggingface.co/Qwen/Qwen3.6-35B-A3B |
| MiniCPM5-15B-A2.5B | Apache-2.0 | Permitted | The card asks users to label AI-generated content where required | https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B-GGUF |
| gpt-oss-20b | Apache-2.0 + `USAGE_POLICY` ("comply with all applicable law") | Permitted | Short usage policy | https://huggingface.co/openai/gpt-oss-20b/blob/main/USAGE_POLICY |
| Sarvam-30B / 105B | Apache-2.0 | Permitted | None found on the card | https://huggingface.co/sarvamai/sarvam-30b |
| Inkling 2 Mini | Apache-2.0 | Permitted; the card says the weights are released "to support research, fine-tuning and integration into third-party products" | A separate Model Acceptable Use Policy is linked from the card (not reviewed) | https://huggingface.co/thinkingmachines/Inkling-2-Mini |

**Summary.** Every shortlisted open model permits fine-tuning. The constraint on fine-tuning comes from **where the training data comes from**: Claude outputs need Anthropic's prior authorization.

## 5. Recommended project rules

1. Tag every Claude-assisted artefact (notes, scenarios, rubrics) with provenance. Exclude such artefacts from any training corpus by default, and enforce this in the data pipeline.
2. A human must review every citation and translation in Claude-assisted content before it ships.
3. Any future LoRA must use human-written data or Apache-2.0 open-model outputs. Otherwise, get written authorization from Anthropic first.
4. Keep the AI disclosure in the chat UI. Keep the crisis path routing to human help, with no diagnostic language.
5. Record in `LEDGER.md` which Anthropic terms (consumer or commercial) govern the project's Claude access.

*Not legal advice.*
