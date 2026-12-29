### Audit worktrees

1. Only inspect the repository the user selected. Run `scripts/worktree-audit.sh [-b <base>] [repo-path]`. Without a base, use the local remote-tracking default or stop and ask for a ref.
2. Cross-check the porcelain listing, branch, merge status, untracked and ignored files, current sessions and work in progress. A clean status does not show whether an agent or application is using a directory. Treat uncertain entries as active. Do not inspect private transcripts.
3. Report a candidate list with paths and evidence. Obtain explicit authorization for each removal. Recheck immediately before removing a worktree. Use Git's normal worktree removal without force, and stop on any warning. Never delete untracked files, unrelated build caches, simulators, or session data.
4. Re-list worktrees and summarize any remaining issues. An audit alone never removes anything.
