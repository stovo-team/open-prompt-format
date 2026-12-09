"""Check the rendered support prompt through a loopback chat endpoint."""

import json
import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from opf import load

PROMPT = Path(__file__).resolve().parents[1] / "examples" / "support.reply.md"
CUSTOMER_MESSAGE = "My package has not arrived. Can you help?"


def message_schema(role, content):
    return {
        "type": "object",
        "required": ["role", "content"],
        "properties": {"role": {"const": role}, "content": {"type": "string", **content}},
    }


class EchoChatHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        if self.path != "/v1/chat/completions":
            self.send_error(404)
            return

        try:
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            content = json.dumps(request["messages"])
        except (KeyError, TypeError, ValueError):
            self.send_error(400)
            return

        body = json.dumps({"choices": [{"message": {"content": content}}]}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> int:
    messages = load(PROMPT).render(customer_message=CUSTOMER_MESSAGE)
    schema = {
        "type": "array",
        "minItems": 2,
        "items": False,
        "prefixItems": [
            message_schema("system", {"pattern": r"\bDo not invent order details\."}),
            message_schema("user", {"const": CUSTOMER_MESSAGE}),
        ],
    }
    with (
        ThreadingHTTPServer(("127.0.0.1", 0), EchoChatHandler) as server,
        TemporaryDirectory(prefix="opf-prompt-smoke-") as tmp,
    ):
        config = {
            "version": 1,
            "endpoints": [
                {
                    "name": "loopback",
                    "provider": "openai-compatible",
                    "base_url": f"http://127.0.0.1:{server.server_port}/v1",
                    "model": "echo",
                }
            ],
            "cases": [
                {
                    "id": "support-reply-message-contract",
                    "input": {"messages": messages},
                    "assert": {"type": "json_schema", "json_schema": schema},
                }
            ],
            "thresholds": {"min_pass_rate": 1.0},
        }
        config_path = Path(tmp) / "gate.json"
        config_path.write_text(json.dumps(config), encoding="utf-8")

        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            return subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "promptbarrier",
                    "run",
                    "--config",
                    str(config_path),
                    "--format",
                    "markdown",
                ],
                env={**os.environ, "NO_PROXY": "127.0.0.1", "PYTHONIOENCODING": "utf-8"},
                check=False,
            ).returncode
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    sys.exit(main())
