# Open Prompt Format

**A repo-first way to write, version, load, and evaluate prompts.** Keep each prompt in one readable file, commit it with your application, and load it from Python, TypeScript, Go, or Rust.

[Syntax proposal](spec/SYNTAX.md) · [OPF v0.3 draft](spec/SYNTAX-0.3.md) · [Release setup](PUBLISHING.md)

> Early proposal and experimental libraries. OPF is not yet an established industry standard.

## Why OPF?

- **One source file per prompt:** metadata, inputs, and chat messages stay together.
- **Git is the source of truth:** review changes, trace releases, and roll back with normal development tools.
- **Portable output:** loaders return ordered `{ role, content }` messages for your provider client.
- **Reproducible identity:** source digests identify files; Git-tagged registry releases identify complete prompt bundles.
- **Bring your own tools:** use Promptfoo for evals; provider and registry integrations remain optional.

## A prompt file

```md
---
format: opf/0.2
id: support.reply
description: Draft a response to a customer support message.
tags: [support, customer-facing]
inputs:
  customer_message:
    type: string
    required: true
---

## system
You help customers with order questions. Be concise, kind, and factual.
Do not invent order details.

## user
{{ customer_message }}
```

The message and input rules are shared by `opf/0.2` and the experimental [v0.3 draft](spec/SYNTAX-0.3.md). v0.3 adds namespaced extension records and compatibility reports; older prompts retain their existing interpretation. Frontmatter schemas are available for [v0.1](spec/frontmatter.schema.json), [v0.2](spec/frontmatter-0.2.schema.json), and [v0.3](spec/frontmatter-0.3.schema.json).

## Start and check a prompt project

The Python package also installs the `opf` command. Create a starter prompt, registry entry, and OPF guidance in `AGENTS.md`:

```sh
python -m pip install ./packages/python
opf init . --id support.reply
opf check .
```

`opf init` preserves existing files and only manages its marked section in `AGENTS.md`; use `--agents no` to skip agent guidance. `opf check --format json` is suitable for CI. Safety findings are heuristic advisories, not a prompt-injection guarantee.

To add a read-only GitHub Actions workflow for prompt and release checks, run:

```sh
opf init . --github
```

This creates `.github/workflows/opf.yml`, which calls the pinned `stovo-team/open-prompt-format` reusable workflow. It runs `opf check` and verifies configured release channels; it does not need model API keys. The generated workflow expects the matching `v0.2.0` GitHub release and Python package to be published first. Until that release gate is complete, install the package from this checkout and run `opf check .` locally; do not treat the generated consumer workflow as live yet.

### Optional paired Promptfoo eval

The reusable workflow also supports a separate paid eval job. It is disabled by default. To opt in, add a `workflow_dispatch` input and pass `run-eval: true`, `prompt-file`, and `eval-config` to the reusable workflow call. Pull requests compare the base commit with the checked-out candidate using the same provider/test matrix. `block-on-regression` defaults to false; provider errors fail the job, while regressions only fail it when blocking is enabled.

Before enabling it, configure a `prompt-eval` GitHub Environment in the consumer repository, add required reviewers, and store `OPENAI_API_KEY` and/or `ANTHROPIC_API_KEY` as environment secrets. The job skips fork PRs and reports `skipped_no_credentials` when no keys are available. The environment approval is the trust boundary because the eval config and prompt adapter come from the caller repository. Provider calls run twice and may incur costs. Raw output, logs, and temporary pair files are deleted; the summary omits prompt text, test inputs, model outputs, and detailed error payloads. The checked-in four-case suite is a configuration example; its behavior against live models has not been verified.

Reports use `unchanged`, `regression`, `improved`, `changed`, `error`, or `ungraded` states. A valid comparison requires the same provider, prompt, and test-index matrix; missing files or a changed matrix stop the comparison. Nondeterministic model responses can change between runs, so a regression is a signal for review rather than proof that a prompt is worse. Ungraded results are not passes, and source diffs alone do not measure behavior quality.

Compare a release with the current working tree:

```sh
opf diff support.reply --base 1.0.0 --target working-tree
```

The report identifies a stable shared message prefix as evidence that a provider cache may be usable. It does not claim a cache hit; only provider runtime signals can confirm that.

## Find and migrate existing prompts

The Python CLI can scan a repository and preview a conversion locally. A preview does not write files:

```sh
opf scan .
opf migrate inspect prompts/legacy.md --role system --format json
opf migrate apply prompts/legacy.md --role system
```

The first adapters cover plain Markdown, simple Jinja, a documented offline OpenAI snapshot JSON shape, LangChain serialized prompt templates, static CrewAI templates, and literal AutoGen `system_message` values. Framework runtime behavior, dynamic expressions, tools, and orchestration are not converted automatically. Review compatibility findings before applying; `--strict` refuses plans that drop or require manual work. See [migration examples and limits](examples/migration/README.md).

Compatibility reporting distinguishes data that is portable in the core, preserved as an associated resource, still dependent on a framework runtime, unsupported behavior needing manual work, and explicit data loss. Both `# role` and `## role` headings are loadable for every core role; `## role` is canonical and single-hash headings are reported with a migration recommendation. Lossy migration is blocked until each exact loss code is accepted with `--accept-loss CODE` and `--register`, which records it in provenance.

## Share integration feedback

Report a source format, framework, or migration blocker using the [adapter or migration request form](https://github.com/stovo-team/open-prompt-format/issues/new?template=adapter-request.yml). Do not include private prompts, customer data, credentials, or proprietary content. A sanitized fixture is optional and submitted separately through the [fixture contribution form](https://github.com/stovo-team/open-prompt-format/issues/new?template=sanitized-fixture.yml), which asks for explicit permission to publish. Requests inform prioritization but do not promise an adapter or format change; see the [triage rubric](docs/integration-request-triage.md).

The [starter project](examples/starter-template/README.md) is currently a checked-in example folder, not a published GitHub template repository. See the [template publication checklist](docs/production-readiness.md#starter-template-publication-gate) before announcing a one-click template.

## Install

Python 0.2.0 is available on PyPI. The npm package is not published yet.

### Python

```sh
python -m pip install open-prompt-format
```

### TypeScript / JavaScript

Until the npm release is ready, build and install from a clone:

```sh
cd packages/typescript
npm install
npm run build
```

Then add the local package to your application with `npm install /path/to/open-prompt-format/packages/typescript`.

### Go (`langchaingo` adapter)

```sh
go get github.com/stovo-team/open-prompt-format/packages/go
```

Includes the core `opf` package and the `langchaingo` adapter (`github.com/stovo-team/open-prompt-format/packages/go/langchaingo`) implementing `prompts.FormatPrompter`, `prompts.MessageFormatter`, and `llms.MessageContent` conversion. See [packages/go/README.md](packages/go/README.md).

### Rust (`langchain-rust` adapter)

Add `open-prompt-format` and `open-prompt-format-langchain` from [packages/rust](packages/rust/README.md):

```toml
open-prompt-format = { path = "/path/to/open-prompt-format/packages/rust/crates/opf" }
open-prompt-format-langchain = { path = "/path/to/open-prompt-format/packages/rust/crates/langchain" }
```

`OpfPromptTemplate` implements `langchain_rust::prompt::MessageFormatter` and `FormatPrompter`. See [packages/rust/README.md](packages/rust/README.md).

## Load and render

Python loads a file directly or looks up an ID in a prompt directory:

```python
from opf import load_by_id

prompt = load_by_id("support.reply", "examples")
messages = prompt.render(customer_message="My order is late.")

print(messages)
# [
#   {"role": "system", "content": "You help customers ..."},
#   {"role": "user", "content": "My order is late."},
# ]
print(prompt.source_digest)  # sha256:<64 lowercase hex characters>
```

TypeScript offers the same operations:

```ts
import { loadById } from "open-prompt-format";

const prompt = await loadById("support.reply", "examples");
const messages = prompt.render({ customer_message: "My order is late." });
console.log(prompt.sourceDigest);
```

Your application passes `messages` to its provider SDK. OPF does not select a model or silently translate provider-specific settings. v0.1 supports string inputs and simple `{{ variable }}` substitution; unsupported template expressions fail validation.

## Local registry

Add one `opf.yaml` to your repository. The included [example config](opf.yaml) maps `support.reply` to the Markdown file. Load the current draft or an exact Git release:

```python
import os
from opf import Registry

registry = Registry.local("opf.yaml")
prepared = registry.get("support.reply").render({"customer_message": "My order is late."})
messages = prepared.messages
receipt = prepared.call_receipt(provider="openai", model=os.environ["LLM_MODEL"], parameters={"temperature": 0.2})
```

```ts
import { Registry } from "open-prompt-format";

const registry = await Registry.local("opf.yaml");
const prepared = (await registry.get("support.reply")).render({ customer_message: "My order is late." });
const messages = prepared.messages;
const receipt = prepared.callReceipt({ provider: "openai", model: process.env.LLM_MODEL!, parameters: { temperature: 0.2 } });
```

The model comes from your application or deployment config. The receipt records its resolved value; OPF does not require a model in the prompt file.

After committing `opf.yaml` and the prompt, create and promote a release:

```sh
opf release support.reply --version 1.0.0
opf promote support.reply@1.0.0 --channel production
git add opf.yaml && git commit -m 'Promote support.reply 1.0.0'
opf verify support.reply --channel production
opf verify-all --registry opf.yaml
opf export support.reply@1.0.0 --output support.reply.json
```

The Python and TypeScript SDKs can load the exported bundle without Git. The Python SDK also wraps existing `.md`/`.j2` files with `renderer: jinja2` when installed with `open-prompt-format[jinja]`; TypeScript explicitly rejects Jinja rendering. Jinja migration can preserve a source as a local registry entry when it cannot prove a core conversion.

To publish a verified OPF release to Langfuse, inspect the mapping first:

```sh
opf publish support.reply@1.0.0 --to langfuse --dry-run
export LANGFUSE_PUBLIC_KEY=...
export LANGFUSE_SECRET_KEY=...
opf publish support.reply@1.0.0 --to langfuse
```

The adapter checks for an existing `opf-v1.0.0` label, verifies matching remote content, and does not move Langfuse's `production` label. `LANGFUSE_BASE_URL` selects a region or self-hosted instance. Jinja2 composites and the `developer` role are rejected because this adapter cannot preserve their behavior.

The adapter also stores the canonical OPF bundle in Langfuse's prompt config. Choose the remote source explicitly when your application needs it:

```python
prepared = Registry.langfuse().get("support.reply", version="1.0.0").render({"customer_message": "Hello"})
```

```ts
const remote = Registry.langfuse();
const prepared = (await remote.get("support.reply", { version: "1.0.0" })).render({ customer_message: "Hello" });
```

Both SDKs verify the bundle digest and compare Langfuse's chat template with the stored source. Choosing a remote registry never happens automatically from environment variables.

## Promptfoo evals

The example config evaluates the checked-in prompt against OpenAI and Anthropic through a small local adapter. The prompt body is not copied into the eval config.

```sh
export OPENAI_API_KEY=...
export ANTHROPIC_API_KEY=...
cd packages/typescript && npm install && npm run build
cd ../..
npx promptfoo eval -c evals/promptfooconfig.yaml
```

Model requests may incur provider charges. Change the providers and test cases in [the Promptfoo config](evals/promptfooconfig.yaml) to match your setup.

To check rendering and transport without provider credentials, run the smoke check with Python 3.11 or later.

```sh
python -m pip install -e packages/python 'promptbarrier==0.1.1'
python evals/promptbarrier_smoke.py
```

The loopback endpoint echoes the rendered messages. The check verifies their order, the instruction against inventing order details, and substitution of a synthetic customer message. Intentional changes to this contract belong in the same PR as updates to the smoke assertions. Use the paired Promptfoo eval above to measure live model behavior.

## Version and digest

In `opf/0.1`, `version` is a human-managed file-level SemVer. In `opf/0.2`, the file omits `version`; `opf release` binds a SemVer to a committed bundle using an annotated Git tag and SHA-256 digest. `source_digest` / `sourceDigest` still identifies one normalized source file. See the [registry contract](spec/REGISTRY.md) for exact rules.

## Development

```sh
python -m pip install -e packages/python
python -m unittest discover -s packages/python/tests -v

cd packages/typescript
npm install
npm test
npm run build

cd packages/go
go test -v ./...

cd packages/rust
cargo test --workspace
```

GitHub Actions runs the Python and TypeScript checks on pushes and pull requests. More detail and the remaining roadmap are in [PLAN.md](PLAN.md).

## Project status

This repository contains experimental v0.1/v0.2 readers, a v0.3 draft, and local registry and migration implementations. The live Promptfoo eval and independent implementations have not yet been run. The format may change before a stable release; migration adapters are intentionally limited and have not been independently validated.

The [registry RFC](docs/registry-rfc.md) describes the wider direction. The local config, Git releases, channels, Python Jinja wrapper, portable export, and initial Langfuse publish/read adapter are implemented. A manual check on 2026-10-06 verified exported-bundle loading without Git, rollback by promoting a prior release, conflict detection for concurrent same-channel promotions, and live publish/read against a self-hosted Langfuse v4 instance. The Langfuse check exercised prompt publication and retrieval through both SDKs; it did not call a model. Hosted Langfuse configurations, provider size limits, independent format implementations, and the live Promptfoo eval remain unverified.

The [production readiness note](docs/production-readiness.md) records the automated and manual checks, plus the remaining production-readiness gates.

## License

The software and specification are released under the [MIT License](LICENSE).
