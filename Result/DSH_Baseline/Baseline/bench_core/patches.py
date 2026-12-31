"""Compose DSH loader overlay patches (``--patch``) for one benchmark task.

Model credentials are never written here: the overlay only names the environment
variable (``apiKeyEnv``) the DSH process should read. The runner resolves the
secret from the user's credential store into the child environment.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
import uuid
# 作用 见 contract.py

BRIDGE_ROW_ID = "bench-tool-bridge" # 为新增的“工具桥”配置行取的固定名字
# DSH 的配置是一行一行的，每行都有个名字（id）。
# render_task_patch 在配置末尾新加“工具桥”这一行时，就把这一行的 id 写成 bench-tool-bridge。
# 它本身只是个固定名字，作用是让生成的配置里能一眼认出“这一行就是我们的工具桥”。
# 也方便我们事后在 patch.yml 里搜索。


# Rows disabled for every benchmark task: network, delegation, workflow, goals,
# todos, skills, interactive questions, background jobs, LLM titles, telemetry.
ALWAYS_DISABLED = (
    "web", "web-search-deepseek", "web-deepseek-api", "web-fetch-http", "tool-web",
    "subagent", "subagent-spawn-in-process", "subagent-fork-in-process",
    "tool-subagent", "tool-subagent-fork", "tool-subagent-control", "tool-subagent-list-agents",
    "agent-team", "tool-agent-team",
    "workflow-ptc", "tool-workflow", "ptc-runtime",
    "tool-todo", "tool-goal", "goal", "goal-round-driver", "command-goal",
    "tool-skill", "skill", "skill-filesystem", "upstream-skills", "skill-office",
    "user-questions", "jobs", "tool-jobs",
    "session-title-llm", "agent-instructions",
    "otel", "session-telemetry-otel", "session-log-deepseek",
    "plan-mode", "repeat-tool-reminder", "commands", "command-feedback",
    "command-compact", "tool-result-pruner",
    "tool-plugin-manager", "plugin-manager", "tool-cordis", "tool-schedule",
    "tool-document", "tool-ask-user", "present", "deliverable-file-references",
) 

# 每一场都要关闭的 DSH 自带功能名单
# render_task_patch 里会逐个遍历它们，每遇到一个就写一条：{"id": rid, "disabled": True}

# Built-in capability rows: kept only when the task asks for them.
BUILTIN_GROUPS = {
    "shell": ("tool-pwsh", "tool-bash", "pwsh-sandbox", "bash-sandbox"),
    "fs": ("tool-fs", "tool-fs-search"),
    "extra": (),
} 
# 把“自带功能”按能力分了组：
# shell 组是四个命令行相关的名字，fs 组是文件读写相关的两个名字，extra 组暂时是空的。
# 实际没被用上

BRIDGE_PLUGIN = Path(__file__).resolve().parent / "plugins" / "bridge" / "index.mjs" 
# BRIDGE_PLUGIN 是 bench_core/plugins/bridge/index.mjs 这个文件的完整路径

@dataclass
class ProviderSpec:
    """A model route DSH can reach through the pi-ai adapter (or deepseek-official)."""

    provider: str # 供应商
    model: str # 模型名称
    api_key_env: str # 环境变量的名字（不直接存 api key）
    base_url: str | None = None # base url
    display_name: str | None = None # 展示时的名称
    api: str = "openai-completions" # 走 OpenAI 兼容的 chat completions 协议
    context_window: int = 1024000 #  声明给 DSH 的上下文窗口
    # A single model step may spend a long time reasoning; 32k cut off DeepSeek V4.1
    # mid-analysis on data-heavy tasks. The provider accepts up to 384k.
    max_tokens: int = 131072 # max_tokens 默认 131072
    compat: dict | None = None # 可选的兼容性开关（给 pi-ai 适配器用），默认 None
    headers: dict[str, str] | None = None # optional provider-level HTTP headers


# 2026-12-19: 默认模型改为 OpenCode Go 的 subq-savant-1.4-free（免费不限次、原生读图）。
# 2026-12-24: 1.4-free 已弃用；KC-Bench 不需要多模态，按用户要求改用 OpenCode Go 的
# 另一个免费模型 Beam Contributor 1.0（/models id = "beam-contributor"）。
# 2026-12-24 17:xx: Beam 冒烟间歇 403 RegionError 且极慢（25min 未跑完一题）；
# 用户要求改用 Iceman Contributor Free（/models id = "iceman-contributor-free"，
# name = "Iceman Contributor Free"，Stealth model free for a limited time：
# text-only、cost = 0、limited_regions = false、training = true、context 1,048,576 /
# output 131,072、tools supported）。
# 凭据仍只写环境变量名，运行时由 runtime.build_env 从凭证库 refs 注入子进程。
# OpenCode Go 网关要求 x-opencode-session 路由头和浏览器化 User-Agent。
# 2026-12-25 learning 轮：按用户指定改走 ZenMux 网关的 dots-studio/dots3-note-prev
# （/models: Dots Studio: Dots3-Note Preview (Free)，context_length 393100，
#  max_tokens 393100，输入 text/image/video/audio，输出 text，支持 reasoning 与 tools）。
# 只改适配层的模型路由，不改任何 benchmark 数据/题面/金标/判分器。
# 凭据只写环境变量名，运行时由 runtime.build_env 从凭据库 refs 注入子进程。
# ZenMux 是 OpenAI 兼容（非流式/流式 tool_calls、reasoning 均为 chat completions 字段）。
ZENMUX_BASE_URL = "https://zenmux.ai/api/v1"
ZENMUX_MODEL = "dots-studio/dots3-note-prev"
# 2026-12-27: user requested the directly operated Dots official API, not
# the third-party ZenMux source.  Official docs:
# https://dots.ai/platform/docs  (base https://note3-prev-api.askdiandian.com,
# POST /v1/chat/completions, model dots3-note-prev, 512K context).  The real
# credential lives only in the DSH credential store / gateway process; the
# overlay below names its environment variable, never the value.
DOTNOTE_BASE_URL = "https://note3-prev-api.askdiandian.com/v1"
DOTNOTE_MODEL = "dots3-note-prev"
DOTNOTE_PROVIDER = "dotnote"
DEFAULT_PROVIDER = ProviderSpec(
    provider=DOTNOTE_PROVIDER,
    model=DOTNOTE_MODEL,
    api_key_env="DOTNOTE_API_KEY",
    base_url=DOTNOTE_BASE_URL,
    display_name=f"小红书官方 Dots {DOTNOTE_MODEL}",
    # 2026-12-25 12:30: 新 case8/case10 正式轮发现 context_window=131072 会把合法长会话
    # 在 step41/66/26/5 等处以 finish_reason=max-tokens 整题作废（case8 legal、case10 4 题）。
    # model /models: context_length 393100；改回真实 393100，避免提前截断。max_tokens 保持 131072。
    context_window=524288,
    # dots3-note-prev 是 reasoning 模型：实测 32768 的输出上限在 case5 bad-man、case8 archeology、
    # case7 task_402 上被 finish_reason=max-tokens 截断（模型还没给出最终答复）。模型宣称
    # 393100 context/max_tokens；这里至少用回旧默认 131072（原 V4.1 注：32k 会中途截断）。
    max_tokens=131072,
    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"},
) # 默认路由：小红书 Dots API 官方源（2026-12-27 起）


def model_patch(
    prov: ProviderSpec = DEFAULT_PROVIDER, # 不传就用 DEFAULT_PROVIDER
    *, # 星号 * 表示它后面的参数只能按名字传
    max_tokens: int | None = None # max_tokens
) -> list[dict]: # 把“用哪个模型”写成两条配置
    """The model-routing overlay (llm-pi-ai provider + default model)."""
    if prov.provider == "deepseek-official": # 走官方路线的话，不需要额外加什么，所以返回空
        return []
    cfg: dict[str, Any] = {
        "displayName": prov.display_name or prov.provider,
        "apiKeyEnv": prov.api_key_env,
        "api": prov.api,
        "models": [{
            "id": prov.model, "name": prov.model, "contextWindow": prov.context_window,
            "maxTokens": max_tokens or prov.max_tokens,
            # V4.1 Flash on Ark accepts image input; declare it so read_image works.
            # ZenMux dots3-note-prev: input modalities text/image/video/audio, output text.
            "input": ["text", "image"],
            **({"compat": prov.compat} if prov.compat else {}),
        }],
    } # 造一个 cfg 字典
    if prov.base_url:
        cfg["baseURL"] = prov.base_url
    if prov.headers:
        cfg["headers"] = dict(prov.headers)
    # 2026-12-24 21:xx: iceman-contributor-free 出现持续数十秒的 429 overload 波。
    # DSH llm-retry 默认 normal 只重试 5 次（约 10s）；失败会话里看到同一 step
    # 连续 llm/retry 到 retry=5 后放弃（task_013 在 step22 被 429 终止）。
    # 官方 task timeout（case7 1200s）仍是硬上限，这里让 provider 对这些
    # 可重试错误持续 backoff 到成功或外层超时，而不是约 10s 就整题失败。
    cfg["retryPolicy"] = {
        "mode": "always",
        "backoff": {"initialDelayMs": 1000, "maxDelayMs": 15000, "jitterRatio": 0.2},
    }
    return [
        {"id": "llm-pi-ai", "config": {"providers": {prov.provider: cfg}}},
        {"id": "agent-default-model", "config": {"provider": prov.provider, "model": prov.model}},
    ] # 返回两条 entry

def render_task_patch(
    *,
    system_prompt: str, # 传入一个系统提示词
    builtin_shell: bool = False, # 是否保留 DSH 自带的 shell，默认“不保留”
    builtin_fs: bool = False, # 是否保留 DSH 自带的 文件工具族，默认“不保留”
    builtin_extra: tuple[str, ...] or list[str] = (), # 想额外打开的内置功能 id（元组），默认空。
    bridge: dict | None = None, # bridge=None：工具桥的字典，只有传了它才会插入工具桥那一行
    profile: str = "headless", # 没被用到的形参（历史遗留）
    max_tokens: int | None = None, # max_tokens，只往 model_patch 里传
    provider: ProviderSpec = DEFAULT_PROVIDER, # 模型信息，没填就用默认
    workdir: str | Path | None = None, # 给 DSH 的沙箱配置的 workspaceRoot 用
    insert_pi_ai: bool = False, # 只有 SDK profile 才传 True
    extra_disabled: tuple[str, ...] | list[str] = (), # 额外要关闭的 id
) -> list[dict]:
  
    """Return the overlay entries for one task (model + isolation + persona + bridge)."""
  
    entries: list[dict] = [] # 存返回值
  
    if insert_pi_ai and provider.provider != "deepseek-official":
        entries.append({"insert": [{"id": "llm-pi-ai", "name": "@deepseek-ai/dsh-llm-pi-ai"}]})
    # insert_pi_ai 为 True 且不是 deepseek-official 时，加一条 insert：
    # 新增 id 为 llm-pi-ai 的插件行，name 是 npm 包名 @deepseek-ai/dsh-llm-pi-ai。
    # 这就是给 SDK profile 补装模型适配器的那条。
  
    entries.extend(model_patch(provider, max_tokens=max_tokens))
    # 把 model_patch(...) 返回的两条模型配置分别并进 entries
    # sandbox/approval: benchmark harness already restricts what the model can reach
    # via the tool roster. When tools are present, DSH's own shell is disabled.
  
    entries.append({"id": "sandbox-policy", "config": {
        "mode": "danger-full-access",
        "workspaceRoot": str(workdir) if workdir is not None else ".",
    }})
    # 给 DSH 内置的沙箱改配置：模式设成 danger-full-access（最宽松），工作目录设成 workspaceRoot。
  
    entries.append({"id": "approval", "config": {"policy": "never"}})
    # approval 的 policy 设成 never——无人值守，不弹“要不要允许工具调用”的确认。
  
    for rid in ALWAYS_DISABLED:
        entries.append({"id": rid, "disabled": True})
    # 遍历 ALWAYS_DISABLED，每个名字生成一条“关闭”
    
    if not builtin_shell:
        for rid in ("tool-pwsh", "tool-bash", "pwsh-sandbox", "bash-sandbox", 
                    "persistent-bash", "persistent-pwsh", "terminal-bash", "terminal-pwsh"):
            entries.append({"id": rid, "disabled": True})
    # 如果 builtin_shell 是 False（默认），再关 shell 这一组
    
    if not builtin_fs:
        for rid in ("tool-fs", "tool-fs-search"):
            entries.append({"id": rid, "disabled": True})
    # 如果不给内置文件工具，关 tool-fs、tool-fs-search
  
    for rid in builtin_extra:
        entries.append({"id": rid, "disabled": False})
    # 打开指定的自带功能（它排在前面那些“关闭”后面，用于覆盖）
  
    for rid in extra_disabled:
        entries.append({"id": rid, "disabled": True})
    # extra_disabled 再补一波关闭，给调用方按 profile 微调用
      
    entries.append({"id": "system-prompt", "config": {
        "personaPrefix": system_prompt,
        "includeHarnessIdentity": False,
        "includeRuntimeContext": False,
    }})
    # 给 system-prompt 这一行配置
  
    if provider.provider != "deepseek-official":
        # In SDK profiles the bundled DeepSeek API-key model can be mounted without an adapter;
        # leave it alone (it is lazy) but ensure it cannot be chosen as the default route.
        pass
    # 目前没实质作用，仅保留个壳子
  
    if bridge is not None:
        entries.append({"insert": [{
            "id": BRIDGE_ROW_ID,
            "name": str(bridge.get("path") or BRIDGE_PLUGIN),
            "config": {
                "url": bridge["url"],
                "token": bridge.get("token") or "",
                "timeoutMs": bridge.get("timeoutMs", 600000),
            },
        }]})
    # 如果传了 bridge，追加一条 insert，新增一行工具桥
  
    return entries
    # render_task_patch 返回的是 list[dict]，每一项称为一条 entry。它只有三种写法：
    # 1. {"id": "approval", "config": {...}}	：修改 DSH 已有配置行的内容
    # 2. {"id": "web", "disabled": True}：关掉 DSH 自带的某个功能行（False 则是打开）
    # 3. {"insert": [{"id": ..., "name": ..., "config": {...}}]}	往 DSH 里新增一行
    # id 是 DSH 内部给每个配置项、每个插件行取的名字；
    # disabled 是开关；
    # name 在新增时是“去哪里找这个插件”。

def dump_patch(
    entries: list[dict], # render_task_patch 返回的 entries
    path: Path # 写到哪（返回也是这个 Path）
) -> Path:
    """Write entries as a single-document YAML overlay (top-level list of entries)."""
    import yaml # 第三方库 PyYAML

    path = Path(path) # 统一转成 pathlib.Path 对象
    path.parent.mkdir(parents=True, exist_ok=True) # 建文件
    text = yaml.safe_dump(entries, sort_keys=False, allow_unicode=True) # 把 entries 转成 YAML 文本
    path.write_text(text, encoding="utf-8") # 把转好的文本写入文件
    
    return path
