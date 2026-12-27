# Local LLM cheat sheet

    ollama pull qwen3.5:4b
    client = ollama.Client(timeout=300)
    r = client.chat(model=..., messages=[{"role": "system", "content": s},
                    {"role": "user", "content": text}],
                    format=Model.model_json_schema(), think=False,
                    options={"temperature": 0, "num_predict": 800})
    r.message.content   r.done_reason     # "length" = cut off

Streaming: `client.chat(..., stream=True)`

Errors: `ConnectionError` (server not running), `ollama.ResponseError` (404 = model not pulled), `httpx.TimeoutException`

Eval loop: baseline, one change, rerun, keep or revert.
