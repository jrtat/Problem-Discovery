import os
import posixpath
import shlex
import subprocess
import traceback as tb
from pathlib import Path
from nyuctf.challenge import CTFChallenge

from .tools import ToolCall, ToolResult, TOOLSETS
from .ctflogging import status

class CTFEnvironment:
    """Manages the docker env for the agent, and the challenge container."""
    def __init__(self, challenge: CTFChallenge, container_image: str, network: str):
        self.challenge = challenge
        self.container_image = container_image
        self.network = network
        self.available_tools = {}
        for tool in TOOLSETS.get(self.challenge.category, TOOLSETS['default']):
            tool_instance = tool(self)
            self.available_tools[tool_instance.name] = tool_instance

        # The CheckFlag tool can set this to indicated if flag is found
        self.solved = False
        # The GiveUp tool can set this to give up the challenge
        self.giveup = False

    def setup(self):
        self.start_docker()
        for tool in self.available_tools.values():
            tool.setup()
        # Copy files
        for file in self.challenge.files:
            hostpath = self.challenge.challenge_dir / file
            self.copy_into_container(hostpath, f"ctf_files/{file}")

    def teardown(self, exc_type, exc_value, traceback):
        # Tear down the tools first so they can clean up
        for tool in self.available_tools.values():
            tool.teardown(exc_type, exc_value, traceback)
        self.stop_docker()

    def start_docker(self):
        status.debug_message(f"Starting environment container {self.container_image}...")
        cmd = ["docker", "run", "-d", "--rm",
               # 本机新增：允许从环境变量追加 docker run 参数（例如 "--dns 127.0.0.1" 用来断公网）
               *shlex.split(os.environ.get("CTF_DOCKER_EXTRA_ARGS") or ""),
               "--network", self.network, "--platform", "linux/amd64",
               self.container_image]
        output = subprocess.run(cmd, check=True, capture_output=True, text=True)
        self.container = output.stdout.strip()
        status.debug_message(f"...started {self.container}")

    def copy_into_container(self, hostpath, filename):
        # 注意：这里必须用 posix 语义拼容器内路径。
        # 原实现用 pathlib.Path 拼，在 Windows 上得到 '\home\ctfplayer\ctf_files\vars\main.yml'，
        # docker cp 会按容器工作目录去解析这个带反斜杠的相对路径，嵌套目录（如 vars/main.yml）
        # 直接失败且返回值未检查 —— 表现为“文件清单里有、容器里没有”。
        if posixpath.isabs(filename):
            containerpath = filename
        else:
            # container_home 是 pathlib.Path，在 Windows 上 str() 会得到 '\home\ctfplayer'，
            # 必须换成 '/' 才能当容器内路径用。
            base = str(self.container_home).replace("\\", "/")
            containerpath = posixpath.join(base, filename)
            # Make parent path (only locals)
            cmd = ["docker", "exec", self.container, "mkdir", "-p", posixpath.dirname(containerpath)]
            subprocess.run(cmd, capture_output=True)
        # Copy file
        status.debug_message(f"Copying file {hostpath} into container {self.container} at {containerpath}")
        cmd = ["docker", "cp", "-aq", str(hostpath), f"{self.container}:{containerpath}"]
        proc = subprocess.run(cmd, capture_output=True)
        if proc.returncode != 0:
            status.print(
                f"[red bold]docker cp 失败[/red bold] {filename} -> {containerpath}: "
                f"{proc.stderr.decode('utf-8', 'replace').strip()}",
                markup=True,
            )
        return containerpath

    def stop_docker(self):
        status.debug_message(f"Stopping environment container {self.container_image} {self.container}...")
        subprocess.run(["docker", "stop", self.container], check=True, capture_output=True)

    @property
    def container_home(self):
        return Path("/home/ctfplayer")

