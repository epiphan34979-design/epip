# GrillMyRepo

**Turn your repository into a mock technical interview.** · [简体中文](README.md)

A Codex skill that follows a real code path, asks one question at a time, and ties feedback to a file, symbol and line. Each follow-up changes a condition based on your answer.

## Code drills

After installation, type `$grill-my-repo` inside a Python project. The skill masks a real branch and compares your expression against the original on synthetic fixtures. Try `$grill-my-repo Give me a fill-in drill from examples/checkout`. Ask to export a standalone HTML report under `~/.grill-my-repo/` (Chinese labels).

Automatic checks require Python 3.10+ and support a subset of expressions including comparisons, Boolean logic, indexing, len and dict.get. The interpreter never runs the project or arbitrary submitted code. Sample agreement covers only the selected fixtures. Other cases receive manual feedback.

## Oral interview

From the project root, use the [PowerShell or shell install commands](README.md#安装) to copy `skills/grill-my-repo` into your Codex skills directory. Open a fresh Codex session here and try:

```text
$grill-my-repo Interview me on examples/checkout. Start with payment failures.
```

> **Interviewer** A customer buys two of the four boxes in stock. Payment times out. How many remain?
>
> **You** Four. The handler restores the inventory.
>
> **Interviewer** Correct for a timeout. [checkout](examples/checkout/orders.py#L10-L17) catches TimeoutError. How many boxes remain if the payment function raises ValueError instead?

In your own repository, ask for a strict mock interview with feedback at the end, or check a resume claim against the implementation. Code alone cannot prove authorship or production impact.

## Practice history

Ask to save weak topics at the end, then ask for a fresh scenario next session. Cards are opt-in, stored in plaintext SQLite at `~/.grill-my-repo/practice.db`, and grouped by a hash of the absolute project path. Moving a project changes the key. Deleting the database clears all projects. Source excerpts enter the Codex model context. Use only authorized repositories.

Optional helpers use Python 3.10+ with no extra packages. Only the supplemental AST scanner is Python-specific. Run the [test commands](README.md#本地验证) to check the helpers and sample checkout.
