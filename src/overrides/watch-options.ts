import { parseArgs as parse } from "node:util";
import { parsePrNumber, type WatchMode } from "./types.ts";

const help = `Usage: watch-pr [options]
Watch one pull request, a connected stack, or an immutable queued stack.
JSON (NDJSON while polling) is the default. Use --pretty for human text.

  --owner NAME              GitHub repository owner
  --repo NAME               GitHub repository name
  --pr NUMBER               Pull request number
  --stack                   Watch the connected open stack
  --queued-stack            Watch until the captured PRs merge
  --stack-prs N,...         Bottom-to-top list for --queued-stack
  --interval SECONDS        Poll interval (60)
  --sweep-interval SECONDS  Whole-stack interval (300)
  --timeout SECONDS         Deadline (0 disables it)
  --max-query-errors N      Consecutive query-error budget (5)
  --status-only             Print a single status snapshot
  --allow-draft             Do not treat drafts as a merge gate
  --pretty                  Render a readable table
  -h, --help                Show this help
`;

function pr(value: string) {
  const number = Number(value.trim().replace(/^#/, ""));
  if (!Number.isSafeInteger(number)) throw new Error("Invalid PR number");
  return parsePrNumber(number);
}

function seconds(flag: string, value: string, allowZero = false) {
  const n = Number(value);
  if (!value.trim() || !Number.isFinite(n) || n < 0 || (!allowZero && n === 0)) {
    throw new Error("Invalid --" + flag + " value");
  }
  return n;
}

export function parseArgs(argv: readonly string[]) {
  const text = { type: "string" } as const;
  const flag = { type: "boolean", default: false } as const;
  const { values: v } = parse({
    args: [...argv],
    options: {
      owner: text, repo: text, pr: text, stack: flag, "queued-stack": flag,
      "stack-prs": text, interval: text, "sweep-interval": text, timeout: text,
      "max-query-errors": text, "status-only": flag, "allow-draft": flag,
      pretty: flag, help: { type: "boolean", short: "h" },
    },
  });
  if (v.help) return null;
  if (v.stack && v["queued-stack"]) throw new Error("--stack conflicts with --queued-stack");
  if (v["stack-prs"] !== undefined && !v["queued-stack"]) {
    throw new Error("--stack-prs requires --queued-stack");
  }
  const stackPrs = v["stack-prs"]?.split(",").map(pr) ?? [];
  if (new Set(stackPrs).size !== stackPrs.length) throw new Error("Duplicate PR in --stack-prs");
  const maxQueryErrors = Number(v["max-query-errors"] ?? 5);
  if (!Number.isSafeInteger(maxQueryErrors) || maxQueryErrors < 1) {
    throw new Error("--max-query-errors must be a positive integer");
  }
  const mode: WatchMode = v["queued-stack"] ? "queued-stack" : v.stack ? "stack" : "single";
  return {
    owner: v.owner ?? null, repo: v.repo ?? null,
    pr: v.pr === undefined ? null : pr(v.pr),
    mode, stackPrs, statusOnly: v["status-only"], pretty: v.pretty,
    polling: {
      interval: seconds("interval", v.interval ?? "60"),
      sweepInterval: seconds("sweep-interval", v["sweep-interval"] ?? "300"),
      timeout: seconds("timeout", v.timeout ?? "0", true),
      maxQueryErrors, allowDraft: v["allow-draft"],
    },
  };
}

export function readOptions(argv: readonly string[], io: {
  stdout: (text: string) => void;
  stderr: (text: string) => void;
}) {
  try {
    const parsed = parseArgs(argv);
    if (parsed) return parsed;
    io.stdout(help);
    return 0;
  } catch (error) {
    io.stderr("error: " + (error instanceof Error ? error.message : String(error)) + "\n");
    return 64;
  }
}
