# Prompt log

## 1. First call
- Prompt: Say hello in five words.
- Tokens (in / out):
- Result:
- Learned:

## 2. System prompt vs user message
- Prompt: "Summarise the grant in one sentence." + sample grant text
- Tokens, system version:
- Tokens, user-only version:
- Difference in output:
- Learned:

## 3. Temperature 0 vs 1 (five runs each)
- Unique outputs at 0:
- Unique outputs at 1:
- Learned:

## Evaluation runs
- baseline: 7/20
- + role: 5/20 (reverted)
- + fewshot: 18/20 (kept)
- + steps: 18/20 (reverted)
