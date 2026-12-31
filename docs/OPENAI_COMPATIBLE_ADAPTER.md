# Optional OpenAI-Compatible Runtime Adapter

Model Ascension includes an optional, dependency-free adapter for chat-completions endpoints that implement the common OpenAI-compatible request/response shape.

## Supported use

It may work with local inference servers and hosted providers that explicitly expose this compatible protocol. Compatibility must be confirmed for the target server; provider-specific features and non-compatible APIs are not covered.

No request is made during import or client construction. A request occurs only when application code explicitly calls `complete()`.

```python
from model_ascension.openai_compatible import OpenAICompatibleChatClient

# Example local endpoint; configure the model name supported by your server.
client = OpenAICompatibleChatClient(
    "http://127.0.0.1:11434/v1",
    model="your-local-model",
    timeout=90,
)

result = client.complete([
    {"role": "user", "content": "Explain context engineering in simple terms."}
])
print(result["content"])
```

For a hosted endpoint, pass a credential explicitly or name an environment variable:

```python
client = OpenAICompatibleChatClient(
    "https://provider.example/v1",
    model="provider-model-id",
    api_key_env="MY_PROVIDER_API_KEY",
)
```

## Security and limitations

- The caller must explicitly choose the endpoint. Never pass private data to a hosted endpoint without authorization.
- Do not hard-code API keys or commit them. Environment variables are preferable.
- The adapter does not discover models, bypass authentication, or make a provider's API OpenAI-compatible.
- It currently supports text chat messages only; multimodal payloads and tool/function calling require a future explicit extension.
- Local endpoints should be bound to trusted interfaces and protected according to the runtime's security guidance.
- Network errors and malformed responses raise explicit exceptions; applications should handle them.
- The portable `SKILL.md` remains useful without this adapter.
