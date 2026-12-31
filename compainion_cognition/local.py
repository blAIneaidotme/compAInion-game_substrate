"""Private, CPU-only llama.cpp service. Only trusted host configuration supplies paths."""
import http.client
import json
import math
import socket
import subprocess
import tempfile
import time
from pathlib import Path


class _Connection(http.client.HTTPConnection):
    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(self.timeout)
        self.sock.connect(self.host)


class Local:
    def __init__(self, binary, model, *, embeddings=False, threads=2):
        if type(threads) is not int or not 1 <= threads <= 2:
            raise ValueError("F1 trial allows one or two inference threads")
        self.directory = tempfile.TemporaryDirectory(prefix="cgs-")
        self.host = self.directory.name + "/model.sock"
        self.model = Path(model).name
        self.embeddings = embeddings
        self.capabilities = {"embed"} if embeddings else {"select", "reply"}
        self.log = tempfile.TemporaryFile()
        args = [str(binary), "--offline", "--host", self.host, "-m", str(model),
                "-ngl", "0", "-t", str(threads), "-tb", str(threads),
                "-c", "2048", "-np", "1", "-cram", "0", "--no-webui"]
        if threads == 1:
            args += ["--prio", "-1", "--poll", "0", "--poll-batch", "0"]
        args += (["--embedding", "--pooling", "mean", "-b", "2048", "-ub", "2048"]
                 if embeddings else ["--reasoning", "off"])
        start = time.monotonic()
        self.process = None
        try:
            self.process = subprocess.Popen(args, stdout=self.log, stderr=subprocess.STDOUT)
            while time.monotonic() - start < 150:
                if self.process.poll() is not None:
                    self.log.seek(0)
                    raise RuntimeError(self.log.read()[-1500:].decode(errors="replace"))
                try:
                    if self._request("/health", None, 1).get("status") == "ok":
                        self.startup = time.monotonic() - start
                        return
                except (OSError, ValueError, http.client.HTTPException):
                    pass
                time.sleep(.05)
            raise TimeoutError("local model startup")
        except BaseException:
            self.close()
            raise

    def _request(self, path, data, timeout):
        conn = _Connection(self.host, timeout=timeout)
        try:
            conn.request("GET" if data is None else "POST", path,
                         None if data is None else json.dumps(data),
                         {"Content-Type": "application/json"})
            response = conn.getresponse()
            raw = response.read(1048576)
            if response.status != 200:
                raise ValueError(raw[:300])
            return json.loads(raw)
        finally:
            conn.close()

    def generate(self, prompt, choices=(), limit=32, timeout=30, *, literal=False):
        if self.embeddings or not 0 < len(prompt) <= 2048 or not 1 <= limit <= 64:
            raise ValueError("unsupported generation request")
        data = dict(messages=[dict(role="user", content=prompt)], temperature=0,
                    seed=42, max_tokens=limit, cache_prompt=False)
        if choices and literal:
            # Some chat templates prefill tokens incompatible with a schema grammar.
            # Constrain generation to exactly the same objects using literal GBNF.
            data["grammar"] = "root ::= " + " | ".join(
                json.dumps(json.dumps({"choice": choice})) for choice in choices)
        elif choices:
            data["json_schema"] = dict(type="object", properties={
                "choice": dict(type="string", enum=list(choices))},
                required=["choice"], additionalProperties=False)
        result = self._request("/v1/chat/completions", data, timeout)
        return result["choices"][0]["message"]["content"], result["timings"]

    def embed(self, texts, timeout=10):
        if (not self.embeddings or not 1 <= len(texts) <= 64 or
                any(not isinstance(t, str) or not 0 < len(t) <= 512 for t in texts)):
            raise ValueError("unsupported embedding request")
        data = self._request("/v1/embeddings", {"input": texts}, timeout)
        rows = sorted(data["data"], key=lambda r: r["index"])
        if [r["index"] for r in rows] != list(range(len(texts))):
            raise ValueError("missing or duplicate embedding")
        vectors = [r["embedding"] for r in rows]
        if any(not v or len(v) != len(vectors[0]) or not all(map(math.isfinite, v))
               or not any(v) for v in vectors):
            raise ValueError("invalid embedding")
        return vectors

    def close(self):
        if self.process is not None and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.log.close()
        self.directory.cleanup()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
