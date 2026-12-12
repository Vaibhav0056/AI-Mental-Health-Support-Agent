# SafeSpace debugging prompt

Use [the codebase guide](CODEBASE.md) for current API contracts and [the README](README.md)
for startup commands. Read the current source files before suggesting edits.

~~~text
I am debugging SafeSpace, a FastAPI and Streamlit mental health support demo.
Use the source in this checkout to confirm the behavior.

When answering, name the file and function that need a change. Preserve user confirmation
for trusted-contact calls and the safe fallbacks for external services. If runtime data is
needed, suggest a command that does not expose API keys, call tokens, or chat content.

Problem:
[Describe the behavior, expected outcome, and sanitized error output.]
~~~
