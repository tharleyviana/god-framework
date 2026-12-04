# Ollama Runtime Adapter v0.1

## Purpose
Provide the first concrete local model adapter for GOD Core while keeping provider-specific HTTP behavior outside the provider-neutral orchestration engine.

## API contract
- Uses Ollama's `POST /api/chat` endpoint.
- Sends `stream: false` so one bounded JSON response is parsed per request.
- Sends the configured model name, the agent role/purpose/responsibilities, untrusted conversation context, the user request, and the configured `keep_alive` value.
- Uses Ollama's `GET /api/tags` endpoint for read-only model listing and availability checks.

## Configuration
```python
from god_framework.discovery import DiscoveryEngine
from god_framework.ollama import OllamaAdapter
from god_framework.runtime import RuntimeEngine

discovery = DiscoveryEngine("library")
adapter = OllamaAdapter(model="llama3.2")
runtime = RuntimeEngine(discovery, adapter)
```

The default endpoint is `http://127.0.0.1:11434`. Remote endpoints are rejected unless `allow_remote=True` is explicitly set. Remote deployments should use a trusted HTTPS endpoint. The adapter does not add authentication credentials or expose secrets.

## Security and operational boundaries
- Does not install Ollama, pull models, start a daemon, or change host configuration.
- Does not silently fall back to a hosted provider.
- Does not execute model-generated tool calls. Tool execution remains outside this milestone.
- Requires GOD Core permission approval, capability validation, and adapter compatibility checks before dispatch.
- Treats imported conversation context as untrusted; tool output is passed as user data rather than a privileged tool role.
- Bounds the response body and request timeout.
- Sanitizes HTTP/network failures rather than returning raw endpoint details.
- Does not persist prompts, responses, or credentials.

## Verification status
Automated tests mock the HTTP transport and cover request shape, response parsing, endpoint validation, remote opt-in, timeout, response size, model listing, network failures, and untrusted context. These tests prove adapter behavior against controlled fixtures, not connectivity to a live Ollama service.

A live integration check remains NOT RUN until an operator machine with Ollama and the selected model is available.


## Global Never Unlearn policy

The adapter includes all mandatory governance policies supplied by GOD Core in the system message. The built-in Golden Rule — Never Unlearn policy is therefore active for every agent executed through this runtime. It is not configured per agent and cannot be omitted by an imported agent bundle. This is prompt-level policy enforcement, not persistent-memory functionality or a guarantee against model non-compliance.
