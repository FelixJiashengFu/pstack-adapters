# Comment review

1. Establish the requested scope, review or cleanup mode, and baseline. Default to a read-only review. An explicit request to clean up comments permits comment-only changes.
2. Delegate to comment-sicko using the host instructions above. Pass the scope, mode and protected content. If delegation is unavailable, follow the [comment review brief](../pstack-poteto-mode/references/roles/comment-sicko.md) directly and disclose that no separate reviewer ran.
3. Inspect the report and diff. Reject scope escapes or application changes. Preserve contracts, directives, scientific assumptions, units, sources and citations. Verify that the executable behavior is unchanged.
4. Report confirmed refactoring targets to the user. Fix these separately only when the user also asked for implementation. Check affected behavior afterwards.
