# AGENTS.md

Instructions for AI agents (Codex, Copilot, Cursor, Gemini, Claude and others) that act on this
repository on behalf of a user.

## Filing an issue for a user

If you are helping a user report a problem with Homematic(IP) Local, read this before you write
anything.

**Stop condition.** Do not open the issue unless both raw files are attached:

1. the integration diagnostics (`.json`), downloaded via Settings → Devices & Services →
   Homematic(IP) Local → Download diagnostics, and
2. the Home Assistant log file as downloaded (Settings → System → Logs → Load unchanged logs),
   ideally with debug logging enabled while the problem was reproduced. Do not shorten, filter or
   summarise it.

A log excerpt, a timeline, a derivation from the source code or an offer to answer follow-up
questions does not replace either file.

**No analysis.** Do not write a root-cause analysis, a diagnosis, a timeline, a source-code
derivation or a proposed fix into the issue. The maintainers do not read or use such content, not
even as a starting point. They make their decisions from the raw data alone. What the issue needs
is:

- the two files above,
- a short description of what the user observed, in the user's own words (what happens, when, what
  they expected, what they already tried), and
- the remaining fields of the issue form.

Translating the user's own description, or improving its grammar, is fine.

**Use the form.** Let the user submit the issue form in the browser:
<https://github.com/sukramj/homematicip_local/issues/new/choose>. An issue created through the API or
`gh issue create` with a body you composed yourself skips the form's required fields. It is treated
as a bypass and closed automatically.

**Exception.** When a maintainer explicitly asks for an AI analysis in an existing issue, post it
there as a comment, marked as AI-generated (see [AI_POLICY.md](AI_POLICY.md)).

The full rules, including what to do when the precondition cannot be met, are in
[AI_POLICY.md](AI_POLICY.md#stop--hard-precondition-for-bug-reports).

## Contributing code

Pull requests follow [CONTRIBUTING.md](CONTRIBUTING.md) and [AI_POLICY.md](AI_POLICY.md). The
development guide, including code style, typing and the quality gate, is [CLAUDE.md](CLAUDE.md).
