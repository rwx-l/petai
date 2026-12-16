# Working on Petai

Treat `petai/` as the application project root. Keep application code,
tests, dependencies and local setup instructions here. Run application
checks and [Petai ticket](tickets/) commands here. Follow the
[repository ticket conventions](../AGENTS.md#tickets).

Consult [application decisions](docs/adr/) and the applicable
[shared decisions](../docs/adr/). The v1 prototype is historical context.
Carry an old design forward only when a current requirement justifies it.

Prioritise a working operator session with the official Claude Agent SDK
through the operator's existing subscription. Keep live validation
explicitly authorised and never silently switch to metered usage. Report
what was verified with test doubles and what was verified live. Defer
scheduling and optional infrastructure until the first workflow needs them.
