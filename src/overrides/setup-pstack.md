# Set up pstack for this host

Inventory the available agents, delegation tools and model settings using host-provided information. Never inspect secrets or change provider credentials. Show what was actually detected. Explain when only inline execution is available. Do not claim a delegation test passed until the host reports a completed worker.

Ask for an execution budget and role preferences. Offer a single worker for small work, two independent workers for standard work or a wider panel within current host limits. Inherit the current model by default. Offer per-role model choices only if the host explicitly supports them and the user can access those models. Do not substitute unsupported model identifiers.

Summarize the requested settings and apply them to subsequent pstack tasks in this chat. If the user explicitly asks to persist a plan, offer a project-local .pstack/preferences.json with integer max_workers (1 to 8) and boolean review_only. Explain changes before updating an existing file. Never persist free-form instructions, provider names, tokens or shell commands in this file. Use host settings for persistent model selection.
