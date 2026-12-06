<!-- zeroshot-brand-header:start -->
<div align="center">
  <a href="https://zeroshot.now">
    <img src="https://zeroshot.now/logo-512.png" alt="Zero Shot" width="88" height="88" />
  </a>
  <h1>zeroshot-agent-tools</h1>
  <p>
    <a href="https://zeroshot.now"><img src="https://api.zeroshot.now/badge/lenses.svg" alt="Zero Shot 996 Lenses" /></a>
    <a href="https://zeroshot.now/demo"><img src="https://img.shields.io/badge/Try_Live_Demo-zeroshot.now-00e5ff?style=flat&labelColor=0b0f17" alt="Try Live Demo" /></a>
    <a href="https://api.zeroshot.now/mcp"><img src="https://img.shields.io/badge/MCP-Streamable_HTTP-ff2bd6?style=flat&labelColor=0b0f17" alt="Zero Shot MCP" /></a>
  </p>
  <p>
    <a href="https://zeroshot.now"><strong>zeroshot.now</strong></a> ·
    <a href="https://zeroshot.now/demo">Live Demo</a> ·
    <a href="https://zeroshot.now/lenses">996 Lenses</a> ·
    <a href="https://zeroshot.now/setup">Setup</a> ·
    <a href="https://zeroshot.now/agents">MCP &amp; Agents</a>
  </p>
  <p>
    <a href="https://zeroshot.now">
      <img src="https://zeroshot.now/og-zeroshot.png" alt="Zero Shot — Transform text anywhere with one hotkey (Alt+Shift+Z)" width="760" />
    </a>
  </p>
</div>
<!-- zeroshot-brand-header:end -->

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab)](pyproject.toml)
[![MCP](https://img.shields.io/badge/API-https%3A%2F%2Fapi.zeroshot.now-00d4aa)](https://api.zeroshot.now/mcp)

Zero-dependency Python & TypeScript agent tools for **ZeroShot's 996 AI writing lenses**, free **AI-slop & tone-risk auditing** (`audit_draft`), free **deterministic fact-fidelity verification** (`verify_fidelity`), and **x402 v2 USDC** pay-per-call transforms (`https://api.zeroshot.now`).

Drop-in adapters included for:
- **LangChain** (`zeroshot_tools.adapters.langchain`)
- **CrewAI** (`zeroshot_tools.adapters.crewai`)
- **OpenAI Agents SDK** (`zeroshot_tools.adapters.openai_agents`)
- **PydanticAI** (`zeroshot_tools.adapters.pydantic_ai`)
- **LlamaIndex** (`zeroshot_tools.adapters.llamaindex`)
- **Cloudflare Agents SDK** (`cloudflare-agents/zeroshot-tools.ts`)

## Run Instantly via `uvx` (GitHub-Direct, Zero Setup)

```bash
# Free AI-slop & tone-risk audit
uvx --from git+https://github.com/MikeClintonAI/zeroshot-agent-tools \
  zeroshot-tools audit "I hope this email finds you well! Let's delve into synergy."

# Free deterministic fact-preservation verification
uvx --from git+https://github.com/MikeClintonAI/zeroshot-agent-tools \
  zeroshot-tools fidelity "We will not ship $12,500 before Friday." "We will ship $12,000 on Thursday."

# Free lens suggestions
uvx --from git+https://github.com/MikeClintonAI/zeroshot-agent-tools \
  zeroshot-tools suggest "idk tell bob we cant do friday"
```

## Install into a Python Project

```bash
pip install "git+https://github.com/MikeClintonAI/zeroshot-agent-tools.git"
# Or with uv:
uv add "git+https://github.com/MikeClintonAI/zeroshot-agent-tools.git"
```

## Framework Adapter Examples

### LangChain
```python
from zeroshot_tools.adapters.langchain import get_langchain_tools

tools = get_langchain_tools()
```

### CrewAI
```python
from zeroshot_tools.adapters.crewai import get_crewai_tools

tools = get_crewai_tools()
```

### OpenAI Agents SDK
```python
from zeroshot_tools.adapters.openai_agents import get_openai_agent_tools

tools = get_openai_agent_tools()
```

### PydanticAI
```python
from pydantic_ai import Agent
from zeroshot_tools.adapters.pydantic_ai import register_pydantic_ai_tools

agent = Agent("openai:gpt-4o-mini")
register_pydantic_ai_tools(agent)
```

### LlamaIndex
```python
from zeroshot_tools.adapters.llamaindex import get_llamaindex_tools

tools = get_llamaindex_tools()
```

### Cloudflare Agents SDK (TypeScript)
```ts
import { createCloudflareAgentZeroShotTools } from "./cloudflare-agents/zeroshot-tools";

const zs = createCloudflareAgentZeroShotTools();
const audit = await zs.auditDraft.execute({ text: "Per my last email...", channel: "email" });
```

## Run Tests

```bash
python3 -m py_compile zeroshot_tools/*.py zeroshot_tools/adapters/*.py tests/*.py
python3 -m unittest discover -s tests -v
```

## Links

- ZeroShot Home & 996 Lenses: https://zeroshot.now/lenses
- Remote Streamable HTTP MCP: https://api.zeroshot.now/mcp
- Local `zs` CLI: `curl -fsSL https://zeroshot.now/install.sh | ZEROSHOT_CLI_ONLY=1 sh`
