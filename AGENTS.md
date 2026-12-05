<!-- llm-verifier:solver-guidance:begin -->
## Preparing a submission

Read `docs/solving.md` and `skills/llm-verifier-solver/SKILL.md` in the
verifier source used for this install. A wheel also ships both under
`share/llm-verifier` in its Python environment. Locate that directory with
the same Python used to install the CLI:

```sh
python -c "import sysconfig; print(sysconfig.get_path('data') + '/share/llm-verifier')"
```

The challenge pins llm-verifier at 939a35dbb233c062ae514bd9abc62d3168eba1fc. Read its matching guide.

- Use the challenge's verifier revision for `llm-verifier check --root .`.
- Run the final submission's declared computations through `intake`,
  `prepare-runtime`, and `experiments` without model credentials.
  `test-checkers` runs organizer fixtures, not your candidate's checks.
- Ask a fresh independent subagent to critique the complete final submission,
  protected rules, selected policies and evidence using the guide.
- Fix findings and rerun affected checks and review.
- Report results and omitted steps. Subagent critique is advisory;
  configured-provider review is separate. `simulate` does not judge correctness.
<!-- llm-verifier:solver-guidance:end -->
