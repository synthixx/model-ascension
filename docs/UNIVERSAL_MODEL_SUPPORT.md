# Universal Model Support

Model Ascension has no fixed model-size, provider, or runtime target. It is designed to adapt its workflow to whichever model and tools the host agent exposes.

## Compatibility principle

Compatibility means the operating protocol can be used with a model-capable host. It does not mean every host exposes the same capabilities or that every model will achieve the same results.

The host must expose a usable instruction surface. Tool use, multimodal input, persistent memory, model routing, and local inference depend on the host/runtime and are not created automatically by this Markdown skill.

## Adaptation procedure

1. Identify the current model and runtime when this information is explicitly available.
2. Inspect supported modalities, tool calling, structured output, context/output limits, and relevant policies.
3. Mark unknown capabilities as unknown rather than guessing.
4. Start with a task-appropriate low-cost strategy.
5. Measure outcomes with acceptance checks.
6. Add retrieval, tools, additional passes, specialist models, or human review only where the task and evidence justify them.
7. Record the configuration and limitations so results can be reproduced.

## Model families and sizes

No parameter-count range is required. Compact models may benefit from narrower subtasks, explicit schemas, examples, retrieval, and deterministic validation. Larger models may handle more complex synthesis or planning, but still require evidence and verification. These are hypotheses for strategy selection, not universal claims about every model.

## Multimodal capability

Vision, audio, video, and other modalities are available only when the host model and tools explicitly support them. Model Ascension should inspect actual inputs and outputs, not infer support from a model label. If a required modality is unavailable, state the limitation and request a supported representation or tool.

## Cross-model routing

Routing is optional. It requires an available and authorized destination, a clear reason, a minimal context payload, privacy review, and a fallback path. Never silently move private information to a cloud provider or paid model.

## Evaluation

Evaluate each model/runtime configuration separately. Keep task sets, tools, context budgets, sampling settings, and time/cost limits controlled. Report per-task outcomes and failures. A result on one benchmark does not prove universal capability.
