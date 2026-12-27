import argparse
import sys

import httpx
import ollama

from extract import MODEL, ExtractionError, extract_grant


def stream_summary(text: str) -> None:
    stop_reason = None
    for chunk in ollama.Client(timeout=300).chat(
        model=MODEL,
        messages=[{"role": "user", "content": f"Summarise in one sentence:\n\n{text}"}],
        think=False,
        stream=True,
        options={"num_predict": 300},
    ):
        print(chunk.message.content, end="", flush=True)
        stop_reason = chunk.done_reason
    print()
    if stop_reason != "stop":
        raise ExtractionError(f"Incomplete reply (done_reason={stop_reason})")


def fail(message: str) -> int:
    print(f"Error: {message}", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Extract grant details from text")
    parser.add_argument("text", nargs="?", help="grant text (or pipe it in)")
    parser.add_argument("--stream", action="store_true", help="stream a summary instead")
    args = parser.parse_args(argv)

    text = args.text
    if text is None and not sys.stdin.isatty():
        text = sys.stdin.read()
    if not text or not text.strip():
        return fail("No input. Pass some grant text.")

    try:
        if args.stream:
            stream_summary(text)
        else:
            print(extract_grant(text).model_dump_json(indent=2))
    except (ConnectionError, httpx.ConnectError):
        return fail("Ollama is not running. Start the app or run 'ollama serve'.")
    except httpx.TimeoutException:
        return fail("The model took too long. Try a smaller one.")
    except ollama.ResponseError as e:
        if e.status_code == 404:
            return fail(f"Model not found. Run: ollama pull {MODEL}")
        return fail(f"Ollama error {e.status_code}: {e.error}")
    except ExtractionError as e:
        return fail(str(e))
    return 0


if __name__ == "__main__":
    sys.exit(main())
