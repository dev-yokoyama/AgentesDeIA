# Hermes demo project

This is a fictional sample application created only to demonstrate Hermes.

It includes synthetic examples intended to trigger selected static-analysis checks:
- a fake credential-like value (not a real password or API key);
- dynamic expression evaluation;
- a TODO marker;
- a small test module with assertions.

This is deliberately not production code.

Run from the root of the Hermes repository:

```bash
python -m agent.advanced.final_cli "$PWD/demo/hermes-demo" --review
```
