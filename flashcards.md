# Flashcards

1. **Does the API remember earlier calls?** No. Send the history each time.
2. **What limits local model use?** Your RAM and speed, not a per-token bill.
3. **What does `max_tokens` limit?** Output length.
4. **`done_reason` of `length` means?** The reply was cut off.
5. **Where do standing instructions go?** A `system` message.
6. **Is temperature 0 deterministic?** Not guaranteed.
7. **What can make Ollama ignore a JSON schema?** Some older versions and MLX builds.
8. **How do you allow a missing value?** A nullable type such as `date | None`.
9. **Does a valid schema mean correct values?** No. Evaluate them.
10. **Why check `done_reason` before parsing?** Cut-off JSON raises a confusing validation error.
11. **How do you test without a running model?** Mock the client.
12. **What does a 404 from Ollama usually mean here?** The model is not pulled.
13. **Per-field accuracy vs pass rate?** Each field alone vs all fields right.
14. **Why change one thing at a time?** To know what moved the score.
15. **Why keep eval samples out of the prompt?** It inflates the score.
