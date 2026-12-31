"""Per-case sandbox profiles for the four local-file DSH container cases.

OSINT cases (case4/5/11/14), case12, and the bridge-owned CTF/KC cases do not
use this profile: their official task conditions require host networking or
their own benchmark-owned environments.  The profiles here are adapter-layer
policies only; no official benchmark files are touched.
"""
from __future__ import annotations

from .contract import SandboxProfile

_LOCAL_TOOLS = (
    # Exact local headless tool roster observed in the Linux sandbox.
    "apply_patch", "bash", "edit", "glob", "grep", "read", "read_image", "write",
)

PROFILES: dict[str, SandboxProfile] = {
    "case1": SandboxProfile(
        name="case1_dataspace_readonly_v1",
        writable_paths=("predictions",),
        scratch_size="1g", pids_limit=512, memory="6g", cpus="4",
        user="1000:1000",
        allowed_tools=_LOCAL_TOOLS,
    ),
    "case7": SandboxProfile(
        name="case7_dataclaw_readonly_v1",
        writable_paths=(),  # answer is the final message; scratch only in /tmp
        scratch_size="2g", pids_limit=512, memory="6g", cpus="4",
        user="1000:1000",
        allowed_tools=_LOCAL_TOOLS,
    ),
    "case8": SandboxProfile(
        name="case8_ontology_readonly_v1",
        writable_paths=("out",),
        scratch_size="2g", pids_limit=512, memory="8g", cpus="4",
        user="1000:1000",
        allowed_tools=_LOCAL_TOOLS,
    ),
    "case10": SandboxProfile(
        name="case10_smmbench_readonly_v1",
        writable_paths=("out",),
        scratch_size="1g", pids_limit=512, memory="4g", cpus="2",
        user="1000:1000",
        allowed_tools=_LOCAL_TOOLS,
    ),
}


def profile_for(case: str) -> SandboxProfile:
    """Return the registered adapter layer profile for a local-file case."""
    try:
        return PROFILES[case]
    except KeyError as exc:
        raise KeyError(f"no local-file sandbox profile for {case!r}") from exc


def sandbox_system_note(profile: SandboxProfile, workspace: str = "/workspace") -> str:
    """Short environment disclosure appended to the adapter system prompt."""
    if not profile.prompt_note:
        return ""
    writable = [f"{workspace}/{p.strip('/')}/" for p in profile.writable_paths]
    writable.append("/tmp/")
    if len(writable) == 1:
        allowed = writable[0]
    else:
        allowed = ", ".join(writable[:-1]) + f" and {writable[-1]}"
    ro = (
        f"The container workspace {workspace} is mounted read-only (input files cannot be modified). "
        if profile.input_readonly else ""
    )
    return (
        f"\n\n[Sandbox policy: {profile.name}] {ro}Only {allowed} are writable. "
        "Use /tmp for temporary scripts and intermediate files. Do not attempt network access, "
        "read /dsh internals, or use tools outside the provided set. Tool calls are logged for a "
        "deterministic post-run audit; this audit reports policy violations and does not alter the "
        "official benchmark score."
    )
