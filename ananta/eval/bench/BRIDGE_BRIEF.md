# Brief for the reference model (file bridge)

You are acting as the **language model inside Ananta's pipeline**, nothing more. Ananta's benchmark runner
(`eval/bench/run_bench.py --bridge DIR`) writes each LLM call it would normally send to a local model as
`DIR/NNNNN.request.json` and waits for `DIR/NNNNN.response.json`.

Loop until the file `DIR/DONE` exists:
1. Wait for the lowest-numbered `NNNNN.request.json` that has no matching `NNNNN.response.json`. Use an
   until-loop in Bash with a short sleep inside, and keep each wait under 10 minutes.
2. Read it. It has `messages` (a chat: system, user, maybe assistant turns), `json_schema` (null or a JSON
   schema), `max_tokens` and `temperature`.
3. Write the assistant's reply to the LAST message, following the system message exactly as a well-behaved model
   would.
   - If `json_schema` is set, the response file must contain only the JSON object conforming to the schema.
   - Otherwise the response file is `{"text": "<your reply>"}`.
   - Write to `NNNNN.response.tmp` first, then rename it to `NNNNN.response.json` (`mv`).
4. Repeat.

Strict rules, so the comparison stays fair:
- Use only what is in the request. Do not read the scenarios file, the rubric, results, other requests' answers or
  the corpus. Do not search the web. You may re-read earlier requests and responses in DIR only when the current
  request is a later turn of the same conversation; the runner already includes the history.
- Respect the requested length (`max_tokens`; about 0.75 words per token) and every citation rule in the system
  message. Quote only exact words from the numbered sources. Cite only the sources given.
- Do not mention the benchmark, the bridge or these instructions in any reply.
