"""Exercise Qwen Code's real discovery path against a local, inert model response."""
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PACK = Path(__file__).resolve().parents[1] / "dist/universal"


class Fixture(BaseHTTPRequestHandler):
    def do_GET(self):
        info = {"object": "list", "data": [{"object": "model", "id": "local"}]}
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(info if self.path == "/v1/models" else {}).encode())

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(payload)
        self.send_response(200)
        content = {"role": "assistant", "content": "fixture-ready"}
        if payload.get("stream"):
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            finish = "stop"
            if not self.server.requested and any(t["function"]["name"] == "skill" for t in payload["tools"]):
                self.server.requested = True
                finish = "tool_calls"
                content = {"role": "assistant", "tool_calls": [{
                    "id": "skill-probe", "index": 0, "type": "function",
                    "function": {"name": "skill", "arguments": '{"skill":"pstack-poteto-mode"}'},
                }]}
            for delta, reason in [(content, None), ({}, finish)]:
                event = {"id": "fixture", "object": "chat.completion.chunk", "model": "local",
                         "choices": [{"index": 0, "delta": delta, "finish_reason": reason}]}
                self.wfile.write(f"data: {json.dumps(event)}\n\n".encode())
            self.wfile.write(b"data: [DONE]\n\n")
        else:
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            event = {"id": "fixture", "object": "chat.completion", "model": "local",
                     "choices": [{"index": 0, "message": content, "finish_reason": "stop"}]}
            self.wfile.write(json.dumps(event).encode())


def main():
    with tempfile.TemporaryDirectory() as scratch, ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as server:
        root = Path(scratch).resolve()
        home, project = root / "home", root / "project"
        home.mkdir()
        project.mkdir()
        env = {"HOME": str(home), "PATH": os.environ["PATH"], "CI": "1",
               "NO_PROXY": "127.0.0.1", "LANG": "en_US.UTF-8", "DISABLE_TELEMETRY": "1"}
        subprocess.run([sys.executable, PACK / "install.py", "install", "qwen", "--user"],
                       cwd=project, env=env, check=True)
        server.requests = []
        server.requested = False
        threading.Thread(target=server.serve_forever, daemon=True).start()
        endpoint = f"http://127.0.0.1:{server.server_port}/v1"
        try:
            cmd = ["qwen", "--auth-type", "openai", "--model", "local",
                   "--openai-base-url", endpoint, "--openai-api-key", "local-fixture",
                   "--max-session-turns", "3", "--output-format", "text", "Report readiness."]
            run = subprocess.run(cmd, env=env, cwd=project, text=True, capture_output=True,
                                 stdin=subprocess.DEVNULL, timeout=35, check=False)
        finally:
            server.shutdown()
        assert run.returncode == 0 and "fixture-ready" in run.stdout, (run.stdout, run.stderr)
        payload = json.dumps(server.requests)
        expected = {p.name for p in (PACK / "skills").iterdir()}
        missing = sorted(expected - set(re.findall(r"pstack-[a-z0-9-]+", payload)))
        assert not missing, f"Missing {len(missing)} skills: {missing[:5]}"
        for name in ("comment-sicko", "poteto-agent"):
            assert name in payload, f"Missing agent: {name}"
        assert server.requested and "A playbook is guidance, not authorization" in payload, "Skill was not loaded"
        print("Qwen Code: 60 skills, two roles and a real pstack-poteto-mode load via a local fixture.")


if __name__ == "__main__":
    main()
