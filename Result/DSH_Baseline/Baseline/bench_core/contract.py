"""Data contracts shared by the kernel and every benchmark adapter."""
from __future__ import annotations
# 让所有类型标注在定义时不求值、只存成字符串，保证兼容性，对运行行为没别的影响。

from dataclasses import dataclass, field
# 标准库的数据类工具，用来写"主要是存数据"的类。

from pathlib import Path
# 面向对象的文件系统路径库

from typing import Any, Callable, Optional
# 类型注解用的标准类型

@dataclass
class Limits: # 单个任务的限制
    """Per-task budgets. Wall-clock is enforced by the kernel; steps/tokens are reported."""

    wall_s: float = 900.0 # 时间墙 
    max_steps: Optional[int] = None # 最大步数 
    max_tokens: Optional[int] = None # 最大 token 用量


@dataclass(frozen=True)
class SandboxProfile:
    """Local-file sandbox policy for one task (adapter-owned, opt-in).

    ``writable_paths`` are directories relative to ``/workspace`` that are
    mounted writable on top of an otherwise read-only workspace.  ``/tmp`` is
    always a writable tmpfs.  ``root_readonly`` adds Docker's ``--read-only``
    root filesystem; ``/dsh/home`` (DSH session logs) and the patch/config are
    bind-mounted explicitly.  ``audit_run`` consumes the policy name,
    allowlist, and writable paths for the deterministic post-run audit.
    """

    name: str
    writable_paths: tuple[str, ...] = ()
    input_readonly: bool = True
    root_readonly: bool = True
    scratch_size: str = "1g"
    pids_limit: Optional[int] = 512
    memory: Optional[str] = "6g"
    cpus: Optional[str] = "4"
    no_new_privileges: bool = True
    cap_drop_all: bool = True
    user: Optional[str] = None
    allowed_tools: tuple[str, ...] = (
        "bash", "pwsh", "read", "write", "edit", "apply_patch",
        "glob", "grep", "read_image",
    )
    home_mount: str = "tmpfs"  # tmpfs avoids chmod EPERM on Windows bind mounts (read_image)
    home_size: str = "512m"
    audit: bool = True
    prompt_note: bool = True


@dataclass
class ToolOutcome: # 一个工具调用（连同他的结果）
    """A tool call paired with its result from one DSH turn."""

    call_id: str # DSH 给这次工具调用的编号
    name: str # 工具名
    arguments: Any = None # 模型传进来的参数
    result: Any = None # 工具的结果文本。
                       # 图片不在里面——bridge.call 只把文本 content 存进 tc.result；
                       # 要确认图片是否进了模型上下文，得看 conversation.json 里的 image 块。
    status: str = "pending" # 当前工具调用的状态 
                            # pending | completed | error | missing
    raw_error: Any = None # 原始错误对象

    def as_dict(self) -> dict:
        return {
            "call_id": self.call_id,
            "name": self.name,
            "arguments": self.arguments,
            "result": self.result,
            "status": self.status,
            "raw_error": self.raw_error,
        }

@dataclass
class RunOutcome: # 这是一次 run 的「成绩单」
    """Normalised outcome of one DSH run (one headless process or one SDK turn)."""

    session_id: Optional[str] = None # 会话的 id
    final_text: str = "" # 模型最后的回答
    reason: Any = None # 终止原因
    exit_code: Optional[int] = None # 进程退出码
    events: list[dict] = field(default_factory=list) # 原始事件
    tool_calls: list[ToolOutcome] = field(default_factory=list) # 工具调用列表
    usage: dict = field(default_factory=dict) # token 聚合
    steps: int = 0 # 步数
    duration_s: float = 0.0 # 耗时
    timed_out: bool = False # 是否超时
    stderr_tail: str = "" # stderr 末尾
    error: Optional[str] = None # 错误
    extra: dict = field(default_factory=dict) # 附加字典

    def as_dict(self) -> dict:
        return {
            "session_id": self.session_id,
            "final_text": self.final_text,
            "reason": self.reason,
            "exit_code": self.exit_code,
            "tool_calls": [t.as_dict() for t in self.tool_calls],
            "usage": self.usage,
            "steps": self.steps,
            "duration_s": self.duration_s,
            "timed_out": self.timed_out,
            "error": self.error,
            "stderr_tail": self.stderr_tail[-4000:],
        }


@dataclass
class Submission: # 装「模型交上来的答题材料」
    """Adapter-collected answer material handed to grading."""

    text: str = "" # 文本形式的作答内容
    files: dict[str, str] = field(default_factory=dict) # 附带的「文件」集合
    meta: dict = field(default_factory=dict) # 任意附加信息，留给判分器备用


@dataclass
class Grade: # 装「判分结果」
    """Normalised grade record. ``score`` is benchmark-native (0/1 or a float)."""

    score: Any = None # 分数
    status: str = "unknown"  # 判分处在什么状态
                             # graded | error | skipped | unknown
    detail: Any = None # 判分的细节说明或理由
    meta: dict = field(default_factory=dict) # 判分器想附带的额外信息

    def as_dict(self) -> dict:
        return {
          "score": self.score, 
          "status": self.status, 
          "detail": self.detail, 
          "meta": self.meta
        }

ToolHandler = Callable[[dict], Any]
# 「以一个 dict 为输入，输出任意类型的函数」这种类型，取名为 ToolHandler

@dataclass
class ToolSpec: # 工具的「身份证」
    """
    A benchmark-owned tool exposed to DSH under its original name.

    ``handler`` receives the model's parsed JSON arguments and returns either a
    string / JSON-serialisable value, or ``{"content": str, "conclude_turn": bool}``
    to also end the current DSH turn on success.
    """

    name: str # 工具的名字
    description: str # 一段自然语言说明，告诉模型「这工具是干嘛的、什么时候用」。
                     # 模型靠它决定要不要调。
    input_schema: dict = field(default_factory=lambda: {"type": "object", "properties": {}})
              # 参数的 JSON Schema（一个 dict）
    handler: Optional[ToolHandler] = None # 真正干活的 Python 函数
    validate: Optional[Callable[[dict], Any]] = None # 可选的「门卫」函数
                                                     # 在 handler 之前被调用，检查参数；
                                                     # 不合格就 raise，这次调用就变成错误文本。


@dataclass
class TaskSpec: # 一次任务的「工单」
    """Everything the kernel needs to run one benchmark task."""

    bench: str # 基准编号，由适配器填
    task_id: str # 题目编号
    workdir: Path # 给模型用的那一个工作文件夹
    prompt: str # 发给模型的这一道题
    system_prompt: str = "" # 系统人设（system prompt）
    tools: list[ToolSpec] = field(default_factory=list) # 这次允许模型用的工具列表
    # Built-in DSH tool families to keep. Empty = no built-in tools at all (bridge only).
    builtin_shell: bool = False # 要不要保留 DSH 内置的 shell 工具
    builtin_fs: bool = False # 要不要保留 DSH 内置的文件工具
    builtin_extra: tuple[str, ...] = () # 额外想打开的某个内置 row id
    timeout_s: float = 900.0 # 真正生效的墙钟限时
    isolate_network: bool = False # Docker 容器是否只接内部网（经 relay sidecar 访问模型，无公网）
    max_tokens: Optional[int] = None # 模型一次回复的生成上限
    meta: dict = field(default_factory=dict) # 随手带的标签袋
    limits: Limits = field(default_factory=Limits) # 预算单（目前来看似乎没用）
    sandbox_profile: Optional[SandboxProfile] = None # 本地文件案例的只读/审计策略；None=旧行为

    def __post_init__(self) -> None:
        self.workdir = Path(self.workdir)
