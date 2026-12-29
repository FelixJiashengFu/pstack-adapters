# Build a small bot interface

Confirm which webhook or host-supported automation the user already owns. Inspect its documented input format and authorization method. Do not guess an endpoint or assume the host includes a webhook service. If no endpoint is available, build and test with a loopback fixture.

Design only the requested controls. Show pending, success, failure and retry states. Label the destination and preview the outgoing fields. Require a deliberate user action for each consequential request.

Keep credentials in a server-side secret store. Accept an allowlisted action and validated fields, never arbitrary target URLs or shell commands. Use a bounded request timeout, deduplicate retries and avoid logging sensitive data. Default to a local interface and do not expose it on a network without explicit approval.

Test with inert sample data and the local fixture first. Confirm the intended action, rejected inputs, timeout and duplicate submission behavior. Report exactly which transport was tested. Use a live endpoint only when authorized.
