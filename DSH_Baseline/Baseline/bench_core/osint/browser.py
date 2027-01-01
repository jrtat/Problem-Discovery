"""Playwright MCP browser tools (lazy process, headless Chrome, screenshots)."""
from __future__ import annotations

import base64
import io
import os
import re
import shutil
import time
from pathlib import Path

from ._core import UrlError, clip, now_tag, rel_posix, validate_public_url

PLAYWRIGHT_DEFAULT_NODE = r"C:\JRTAT\Environment\Nodejs\node.exe"
PLAYWRIGHT_DEFAULT_CLI = r"C:\JRTAT\Application\DSH\appendix\mcp\playwright-mcp\node_modules\@playwright\mcp\cli.js"
CHROME_DEFAULT = r"C:\Users\jrtat\AppData\Local\Google\Chrome\Application\chrome.exe"


class BrowserSession:
    """Owns one Playwright MCP stdio server and its output/profile directories."""

    def __init__(self, toolbox):
        self.tb = toolbox
        self.client = None
        self.page_open = False
        self.shot_n = 0

    def _start(self):
        from ._mcp import StdioMcpClient
        root = self.tb.root
        node = os.environ.get("OSINT_NODE", PLAYWRIGHT_DEFAULT_NODE)
        cli = os.environ.get("OSINT_PLAYWRIGHT_MCP", PLAYWRIGHT_DEFAULT_CLI)
        chrome = os.environ.get("OSINT_CHROME_PATH", CHROME_DEFAULT)
        if not Path(node).exists():
            node = shutil.which("node") or node
        if not Path(cli).exists():
            raise RuntimeError("Playwright MCP not found at %s (set OSINT_PLAYWRIGHT_MCP)" % cli)
        if not Path(chrome).exists():
            raise RuntimeError("Chrome not found at %s (set OSINT_CHROME_PATH)" % chrome)
        scratch = root / "scratch"
        profile = scratch / "browser_profile"
        output = scratch / "browser_mcp_output"
        profile.mkdir(parents=True, exist_ok=True)
        output.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ)
        no_proxy = env.get("NO_PROXY", "") or env.get("no_proxy", "")
        if "127.0.0.1" not in no_proxy:
            no_proxy = (no_proxy + ",localhost,127.0.0.1").strip(",")
        env["NO_PROXY"] = no_proxy
        env["no_proxy"] = no_proxy
        args = [node, cli, "--executable-path", chrome, "--user-data-dir", str(profile),
                "--output-dir", str(output), "--headless"]
        return StdioMcpClient(args, env=env, cwd=str(root), name="playwright")

    def _get(self):
        if self.client is not None and self.client.proc is not None and self.client.proc.poll() is None:
            return self.client
        if self.client is not None:
            try:
                self.client.close()
            except Exception:
                pass
            self.client = None
        client = self._start()
        try:
            client._start(timeout=90.0)
        except Exception as exc:
            client.close()
            raise RuntimeError("Playwright MCP startup failed: %s" % exc)
        self.page_open = False
        self.client = client
        return client

    def _call(self, tool, arguments, timeout=90.0):
        client = self._get()
        try:
            return client.call_tool(tool, arguments, timeout=timeout, startup_timeout=90.0)
        except Exception:
            try:
                if client.proc is not None and client.proc.poll() is not None:
                    client.close()
                    self.client = None
                    self.page_open = False
            except Exception:
                pass
            raise

    def close(self):
        client = self.client
        self.client = None
        self.page_open = False
        if client is not None:
            try:
                client.close()
            except Exception:
                pass


_PREFIX = re.compile(r"^### (?:Ran Playwright code|Result)\s*\n```.*?```\s*\n?", re.S | re.M)


def _clean(text):
    text = _PREFIX.sub("", text or "")
    return text.strip()
