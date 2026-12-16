# MCP Harness Packs (`mcph-packs`)

Official and community-contributed Harness Packs for [MCP Harness (`mcph`)](https://github.com/mcp-harness-labs/mcph) ([Documentation](https://mcp-harness-labs.github.io/mcph/latest/)).

A **Harness Pack** extends `mcph` with reusable:
- **Rules** for `mcph doctor run`: checks that inspect tool schemas, OAuth discovery, host compatibility, and best practices.
- **Rubrics** for `mcph eval`: structured criteria and judge rubrics for grading agent session traces.

For complete documentation on using and creating packs, visit the [MCP Harness Documentation](https://mcp-harness-labs.github.io/mcph/latest/extending/packs/).

---

## Catalog of Packs

| Pack | Path | Description |
|---|---|---|
| **`core`** | [`packs/core`](packs/core) | Core rules (`core.tool_name_snake_case`, `core.tool_token_budget`, `oauth.*`) and general evaluation rubric (`core.mcp_session`). |

`core.tool_token_budget` warns when a server's tool definitions exceed 4,000 estimated tokens total or any individual tool exceeds 1,000 estimated tokens. The rule checks connected servers when `builtin:core` is enabled.

---

## Using Packs in `mcph.yaml`

To use a pack from this repository in your `mcph.yaml`, reference it under `extends`:

```yaml
# mcph.yaml
extends:
  # When mcph-packs is installed as a Python dependency
  - builtin:core

  # Or using the Git repository with a pinned tag and pack path
  - git+https://github.com/mcp-harness-labs/mcph-packs.git@v1.0.0#path=packs/core

servers:
  orders:
    command: python
    args: ["-m", "demo.server"]
```

You can inspect the loaded rules and rubrics at any time:

```console
$ mcph pack list
$ mcph doctor rules
```

---

## Python Package API & Discovery

When `mcph-packs` is installed as a Python dependency, standard packs are registered via entry points (`mcph.packs`) and discoverable via Python:

```python
import mcph_packs

# List all available packs
packs = mcph_packs.list_packs()  # ["core", ...]

# Get pack directory Path
core_path = mcph_packs.get_pack_path("core")
# Or direct attribute access
core_path = mcph_packs.core
```

---

## Repository Structure

```text
mcph-packs/
├── pyproject.toml
├── .github/workflows/ci.yml
├── src/
│   └── mcph_packs/            # Package entry points and discovery helpers
├── tests/                     # Packaging and integration tests
└── packs/
    └── <pack-name>/
        ├── mcph-pack.yaml     # Pack manifest (name, version, description, rules, rubrics)
        ├── rules/             # Rule implementations (@doctor_rule)
        │   └── rule_name.py
        ├── rubrics/           # Evaluation rubrics (YAML)
        │   └── rubric_name.yaml
        └── tests/             # Unit tests for the pack
            └── test_rules.py
```

---

## Contributing a Pack

We welcome community contributions for server domains (databases, cloud services, developer tools) and host compatibility checks.

1. **Create a pack directory:** Create `packs/<your-pack-name>/` with a valid `mcph-pack.yaml`.
2. **Implement rules or rubrics:** Add rules under `rules/` or rubrics under `rubrics/`.
3. **Write tests:** Add unit tests in `tests/` verifying your rules against sample `ServerSnapshot` or `RuleContext` objects.
4. **Verify:**
   ```console
   uv run mcph pack verify packs/<your-pack-name>
   uv run pytest packs/<your-pack-name>/tests
   ```
5. **Open a Pull Request:** Submit your contribution for review.

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed authoring guidelines.

---

## License

Apache-2.0
