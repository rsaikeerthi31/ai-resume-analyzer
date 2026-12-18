"""Thin wrapper around the Groq API (no LangChain)."""
import json
import os
import re

from dotenv import load_dotenv
from groq import BadRequestError, Groq

load_dotenv()

DEFAULT_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
MAX_ATTEMPTS = 3


def get_client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not set. Add it to a .env file or enter it in the sidebar.")
    return Groq(api_key=api_key)


def repair_json(text: str) -> str:
    """Fix the most common LLM slip: mismatched or missing closing brackets.

    Walks the text outside of strings with a bracket stack. When a closer doesn't
    match the open bracket, the missing closers are inserted; any still-open
    brackets are closed at the end.
    """
    match = re.search(r"[{\[]", text)
    if not match:
        return text
    text = text[match.start():]
    pairs = {"{": "}", "[": "]"}
    out, stack, in_str, escape = [], [], False, False
    for ch in text:
        if in_str:
            out.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch in pairs:
            stack.append(ch)
        elif ch in "}]":
            # close any brackets left open until we reach the one this closer matches
            while stack and pairs[stack[-1]] != ch:
                out.append(pairs[stack.pop()])
            if not stack:
                break  # stray closer after the top-level object ended
            stack.pop()
        out.append(ch)
        if not stack and ch in "}]":
            break  # ignore anything after the top-level object
    while stack:
        out.append(pairs[stack.pop()])
    return "".join(out)


def parse_json(text: str) -> dict:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return json.loads(repair_json(text))


def call_llm_json(system_prompt: str, user_prompt: str, temperature: float = 0.1) -> dict:
    """Call Groq in JSON mode and return the parsed dict.

    If Groq rejects the model's output as invalid JSON, try to repair what the
    model generated; failing that, retry the request.
    """
    client = get_client()
    messages = [
        {"role": "system", "content": system_prompt + "\nOutput must be valid, complete JSON."},
        {"role": "user", "content": user_prompt},
    ]
    last_error: Exception | None = None
    for _ in range(MAX_ATTEMPTS):
        try:
            response = client.chat.completions.create(
                model=DEFAULT_MODEL,
                messages=messages,
                temperature=temperature,
                response_format={"type": "json_object"},
            )
            return parse_json(response.choices[0].message.content)
        except BadRequestError as exc:
            body = exc.body if isinstance(exc.body, dict) else {}
            err = body.get("error", body)
            if err.get("code") != "json_validate_failed":
                raise
            last_error = exc
            failed = err.get("failed_generation")
            if failed:
                try:
                    return parse_json(failed)
                except json.JSONDecodeError:
                    pass  # unrepairable, retry the request
        except json.JSONDecodeError as exc:
            last_error = exc
    raise ValueError(f"LLM did not return valid JSON after {MAX_ATTEMPTS} attempts: {last_error}")
