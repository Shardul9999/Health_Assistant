#!/usr/bin/env python3
"""Antigravity Dual-Agent Terminal Control Matrix.

Live dual-pane terminal TUI monitoring both agents side-by-side:
  - Agent 1: Antigravity Lead Architect (System Design & Logic)
  - Agent 2: Antigravity Ops Sentinel (Docker, Test Suites & Telemetry)

Usage:
  python3 backend/scripts/antigravity_control.py
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

try:
    from rich.console import Console, Group
    from rich.layout import Layout
    from rich.live import Live
    from rich.panel import Panel
    from rich.text import Text
except ImportError:
    sys.exit("Rich library not found. Run: pacman -S python-rich (or pip install rich)")

BRAIN_DIR = Path.home() / ".gemini" / "antigravity-cli" / "brain"
PRIMARY_ID = "2dc8ffdd-e939-47e6-a5ff-150d3d4f886c"
SUBAGENT_ID = "d8b67b83-e33e-452a-9ea7-53a061f49e03"


def get_docker_telemetry() -> dict[str, str]:
    """Inspects status of project containers."""
    telemetry = {"db": "Offline", "redis": "Offline", "status": "Checking..."}
    try:
        res = subprocess.run(
            ["docker", "ps", "--filter", "name=health_", "--format", "{{.Names}}: {{.Status}}"],
            capture_output=True,
            text=True,
            timeout=2,
        )
        if res.returncode == 0:
            out = res.stdout.strip()
            if "health_db" in out:
                telemetry["db"] = "Online (5432)"
            if "health_redis" in out:
                telemetry["redis"] = "Online (6379)"
            telemetry["status"] = "All Services Healthy" if "health_db" in out and "health_redis" in out else "Degraded"
    except Exception:
        pass
    return telemetry


def parse_agent_transcript(transcript_path: Path | None, max_events: int = 15) -> tuple[str, list[dict]]:
    """Extracts recent actions, tool calls, and state from an Antigravity transcript."""
    if not transcript_path or not transcript_path.exists():
        return "IDLE", [{"time": "", "kind": "info", "action": "Awaiting assignment", "detail": ""}]

    events = []
    current_state = "IDLE"

    try:
        with open(transcript_path, "r", encoding="utf-8", errors="replace") as f:
            lines = [l.strip() for l in f if l.strip()]

        for raw in lines:
            try:
                data = json.loads(raw)
            except Exception:
                continue

            created = data.get("created_at", "")
            t_str = created[11:19] if len(created) >= 19 else ""
            source = data.get("source", "")
            step_type = data.get("type", "")

            # Tool Calls
            tool_calls = data.get("tool_calls", [])
            for tc in tool_calls:
                name = tc.get("name", "tool")
                args = tc.get("args", {})
                current_state = f"EXECUTING ({name})"

                if name == "run_command":
                    cmd = args.get("CommandLine", "").strip("\"'")
                    summary = args.get("toolSummary", cmd[:36])
                    events.append({
                        "time": t_str,
                        "kind": "exec",
                        "action": f"EXEC: {summary}",
                        "detail": cmd[:44] + ("..." if len(cmd) > 44 else ""),
                    })
                elif name in ("read_file", "view_file"):
                    p = args.get("Path") or args.get("AbsolutePath", "")
                    p_name = Path(p.strip("\"'")).name
                    events.append({"time": t_str, "kind": "read", "action": f"READ: {p_name}", "detail": ""})
                elif name in ("write_file", "edit_file"):
                    p = args.get("Path", "")
                    p_name = Path(p.strip("\"'")).name
                    events.append({"time": t_str, "kind": "write", "action": f"WRITE: {p_name}", "detail": ""})
                elif name == "invoke_subagent":
                    role = args.get("Role", "subagent")
                    events.append({"time": t_str, "kind": "delegate", "action": f"DELEGATE: {role}", "detail": ""})
                elif name == "send_message":
                    events.append({"time": t_str, "kind": "msg", "action": "DISPATCH: Inter-Agent Message", "detail": ""})
                elif name == "ask_question":
                    current_state = "AWAITING_USER"
                    events.append({"time": t_str, "kind": "user", "action": "PROMPT: Awaiting User Choice", "detail": ""})
                else:
                    events.append({"time": t_str, "kind": "tool", "action": f"CALL: {name}", "detail": ""})

            # Tool outputs / results
            if source == "MODEL" and step_type == "GENERIC":
                content = data.get("content", "")
                if "PASSED" in content or "passed" in content:
                    for l in content.splitlines():
                        if "passed" in l.lower():
                            events.append({"time": t_str, "kind": "success", "action": f"VERIFIED: {l.strip()[:40]}", "detail": ""})
                            break
                elif "exited with code 0" in content:
                    events.append({"time": t_str, "kind": "success", "action": "OK: Exited with code 0", "detail": ""})
                elif "exited with code" in content or "error" in content.lower():
                    events.append({"time": t_str, "kind": "warn", "action": "WARN: Non-zero exit code", "detail": ""})

            # Cognitive thoughts
            thinking = data.get("thinking", "")
            if thinking and not tool_calls:
                current_state = "ANALYZING"
                summary = thinking.strip().splitlines()[0][:46]
                events.append({"time": t_str, "kind": "think", "action": f"PLAN: {summary}", "detail": ""})

    except Exception as e:
        events.append({"time": "", "kind": "warn", "action": f"Parse error: {e}", "detail": ""})

    return current_state, events[-max_events:] if events else ("IDLE", [{"time": "", "kind": "info", "action": "Standing by", "detail": ""}])


def collect_telemetry() -> dict:
    primary_p = BRAIN_DIR / PRIMARY_ID / ".system_generated" / "logs" / "transcript.jsonl"
    sub_p = BRAIN_DIR / SUBAGENT_ID / ".system_generated" / "logs" / "transcript.jsonl"

    if not sub_p.exists() and BRAIN_DIR.exists():
        for d in sorted(BRAIN_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
            if d.is_dir() and d.name != PRIMARY_ID:
                candidate = d / ".system_generated" / "logs" / "transcript.jsonl"
                if candidate.exists():
                    sub_p = candidate
                    break

    p_state, p_events = parse_agent_transcript(primary_p if primary_p.exists() else None)
    s_state, s_events = parse_agent_transcript(sub_p if sub_p.exists() else None)
    infra = get_docker_telemetry()

    return {
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "infrastructure": infra,
        "agents": [
            {
                "id": "primary",
                "name": "Antigravity Lead Architect",
                "role": "System Architecture & Logic",
                "model": "Gemini 3.8 Flash (High)",
                "conversation_id": PRIMARY_ID[:8] + "...",
                "state": p_state,
                "events": p_events,
            },
            {
                "id": "sentinel",
                "name": "Antigravity Ops Sentinel",
                "role": "DevOps & Test Runner",
                "model": "Gemini 3.8 Flash",
                "conversation_id": SUBAGENT_ID[:8] + "...",
                "state": s_state,
                "events": s_events,
            },
        ],
    }


def build_terminal_panel(agent: dict) -> Panel:
    lines = []
    lines.append(Text.assemble(
        ("MODEL: ", "dim"), (agent["model"], "cyan bold"),
        ("  |  ID: ", "dim"), (agent["conversation_id"], "dim"),
        ("  |  STATE: ", "dim"), (f"[{agent['state']}]", "green bold" if "EXEC" in agent['state'] or "ANALYZ" in agent['state'] else "yellow"),
    ))
    lines.append(Text("─" * 52, style="dim"))

    for ev in agent["events"]:
        kind = ev["kind"]
        t = f"{ev['time']} " if ev.get("time") else ""
        action = ev["action"]
        detail = f"   ({ev['detail']})" if ev.get("detail") else ""

        if kind == "exec":
            lines.append(Text.assemble((t, "dim"), ("▶ ", "green bold"), (action, "bright_white"), (detail, "dim cyan")))
        elif kind == "write":
            lines.append(Text.assemble((t, "dim"), ("✎ ", "magenta bold"), (action, "bright_white")))
        elif kind == "read":
            lines.append(Text.assemble((t, "dim"), ("📖 ", "blue bold"), (action, "white")))
        elif kind == "think":
            lines.append(Text.assemble((t, "dim"), ("⚙ ", "yellow bold"), (action, "yellow italic")))
        elif kind == "success":
            lines.append(Text.assemble((t, "dim"), ("✔ ", "bright_green bold"), (action, "bright_green")))
        elif kind == "delegate":
            lines.append(Text.assemble((t, "dim"), ("⚡ ", "bright_cyan bold"), (action, "bright_cyan")))
        elif kind == "warn":
            lines.append(Text.assemble((t, "dim"), ("▲ ", "red bold"), (action, "red")))
        elif kind == "user":
            lines.append(Text.assemble((t, "dim"), ("? ", "bright_yellow bold"), (action, "bright_yellow")))
        else:
            lines.append(Text(f"{t}{action}", style="dim"))

    return Panel(
        Group(*lines),
        title=f"[bold bright_cyan]{agent['name']}[/] [dim]({agent['role']})[/]",
        border_style="cyan" if agent["id"] == "primary" else "green",
        padding=(1, 2),
    )


def main():
    console = Console()
    console.clear()

    layout = Layout()
    layout.split_column(
        Layout(name="header", size=3),
        Layout(name="body"),
        Layout(name="footer", size=3),
    )
    layout["body"].split_row(
        Layout(name="left"),
        Layout(name="right"),
    )

    header = Text.assemble(
        ("ANTIGRAVITY ", "bold bright_blue"),
        ("DUAL-AGENT CONTROL MATRIX ", "bold bright_white"),
        ("· Real-Time Parallel Execution", "dim"),
        (" | Health Assistant", "cyan"),
    )
    layout["header"].update(Panel(header, border_style="blue"))

    with Live(layout, refresh_per_second=2, screen=True):
        try:
            while True:
                data = collect_telemetry()
                p_agent, s_agent = data["agents"][0], data["agents"][1]
                infra = data["infrastructure"]

                layout["body"]["left"].update(build_terminal_panel(p_agent))
                layout["body"]["right"].update(build_terminal_panel(s_agent))

                footer = Text.assemble(
                    ("POSTGRES+PGVECTOR: ", "dim"), (f"{infra['db']} ", "green bold"),
                    (" | REDIS: ", "dim"), (f"{infra['redis']} ", "green bold"),
                    (" | TIME: ", "dim"), (data["timestamp"], "white bold"),
                    (" | Press Ctrl+C to exit", "dim italic"),
                )
                layout["footer"].update(Panel(footer, border_style="dim"))
                time.sleep(1.0)
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
