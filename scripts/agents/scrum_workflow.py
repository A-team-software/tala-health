#!/usr/bin/env python3
"""SCRUM & Agile agentic workflow runner for TALA Health.

Standard-library only (Python 3.12+) so it runs in GitHub Actions and locally
without extra dependencies.

Handles:
- Routing GitHub events (mentions, slash commands, labels, structured agent
  reports, scheduled digests, and manual dispatch).
- Checking ticket/PR comment sections (`check-reports`) for unhandled tags or
  reports from other agents, and handling each one. This is how a report posted
  by another workflow is picked up: GitHub starts no run for its comments.
- Bot-loop prevention (`<!-- tala-scrum-agent -->`) and public-repo
  collaborator authorization guards.
- Reading repo issues/PRs and (optionally) GitHub Projects v2 via GraphQL.
- Calling Anthropic Messages API when ANTHROPIC_API_KEY is set (reusing
  `.claude/agents/*.md` prompts) with deterministic TALA Health hard-gate
  fallbacks when no API key is configured.
- Tagging the human PM on GitHub (`needs-pm-guidance`) and emailing via SMTP
  when escalation criteria are met.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import smtplib
import ssl
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from email.message import EmailMessage
from pathlib import Path
from typing import Any

AGENT_MARKER = "<!-- tala-scrum-agent -->"
DEFAULT_PM_HANDLE = "ANORAK-MATTFLY"
DEFAULT_STALE_DAYS = 7
DEFAULT_ANTHROPIC_MODEL = "claude-opus-5-6"
REPO_ROOT = Path(__file__).resolve().parents[2]
AGENTS_DIR = REPO_ROOT / ".claude" / "agents"

TRUSTED_ASSOCIATIONS = {"OWNER", "MEMBER", "COLLABORATOR"}
# Comments made with the GITHUB_TOKEN of this repository's own workflows.
WORKFLOW_BOT = "github-actions[bot]"

WORKFLOW_LABELS: dict[str, tuple[str, str]] = {
    "agent:scrum": ("1d76db", "Handled by the SCRUM Master agent"),
    "agent:agile": ("0e8a16", "Handled by the Agile Analyst agent"),
    "agent:escalation": ("d93f0b", "Escalated from another agent"),
    "type:business-req": ("5319e7", "Business requirement to turn into technical challenges"),
    "needs-pm-guidance": ("e99695", "Waiting on product manager guidance or first-principles answer"),
    "status:blocked": ("b60205", "Blocked by dependency, decision, or external gate"),
}

SCRUM_MENTIONS = ("@scrum-agent", "/scrum", "/report")
AGILE_MENTIONS = ("@agile-agent", "/agile", "/decompose")
CHECK_REPORTS_MENTIONS = ("/check-reports",)
ESCALATE_MENTIONS = ("/escalate",)

# Lightweight domain gates grounded in CLAUDE.md, docs/architecture.md, and docs/licences.md.
TALA_GATE_RULES: list[tuple[str, tuple[str, ...], str]] = [
    (
        "Licensing & distribution (`docs/licences.md`)",
        (
            "mammo-clip",
            "mammo-fm",
            "licence",
            "license",
            "commercial",
            "hospital",
            "installer",
            "sybil",
            "model",
            "weights",
            "batmanlab",
        ),
        "Confirm commercial/distribution rights before exposing any model or installer outside internal evaluation.",
    ),
    (
        "Clinical safety & model validity (`backend/config/models/`)",
        (
            "threshold",
            "score",
            "risk",
            "alert",
            "diagnosis",
            "biopsy",
            "cancer",
            "sensitivity",
            "specificity",
            "clinical",
            "study",
        ),
        "Verify metrics/thresholds come only from `make evaluate` model cards and state population limits (CMMD ≠ African cohort).",
    ),
    (
        "Patient privacy & encryption (`exams/protection.py`)",
        (
            "patient",
            "dicom",
            "image",
            "history",
            "log",
            "central",
            "upload",
            "feedback",
            "delete",
            "retention",
            "anonym",
        ),
        "Confirm no patient identity leaks into logs, filenames, git, or TALA Central payloads; verify encryption and retention rules.",
    ),
    (
        "Offline-first & hospital hardware",
        (
            "offline",
            "internet",
            "network",
            "windows",
            "macos",
            "memory",
            "ram",
            "cpu",
            "gpu",
            "redis",
            "postgres",
            "sqlite",
            "update",
        ),
        "Check behavior with no internet, hospital LAN disconnects, SQLite/PostgreSQL parity, and modest PC CPU/RAM limits.",
    ),
    (
        "Plain French clinician UI (`client/lib/core/wording.dart`)",
        (
            "ui",
            "screen",
            "app",
            "client",
            "flutter",
            "french",
            "wording",
            "button",
            "label",
            "message",
            "tab",
            "report",
        ),
        "Ensure all clinician-facing text is plain French with zero AI jargon, reusing `client/lib/core/wording.dart`.",
    ),
    (
        "Architecture boundaries (`docs/architecture.md`)",
        (
            "domain",
            "backend",
            "research",
            "cervix",
            "prostate",
            "chest",
            "breast",
            "api",
            "migration",
            "hospital_link",
        ),
        "Keep `breast/domain/` pure Python, exam contexts isolated, and ensure `backend/` never imports `research/`.",
    ),
]


@dataclass(frozen=True)
class Config:
    repo: str = ""
    pm_handle: str = DEFAULT_PM_HANDLE
    pm_email: str = ""
    project_owner: str = ""
    project_number: int | None = None
    github_token: str = ""
    projects_token: str = ""
    anthropic_api_key: str = ""
    anthropic_model: str = DEFAULT_ANTHROPIC_MODEL
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = ""
    stale_days: int = DEFAULT_STALE_DAYS
    dry_run: bool = False

    @classmethod
    def from_env(cls, *, dry_run: bool = False) -> Config:
        raw_project_num = os.environ.get("PROJECT_NUMBER", "").strip()
        project_number = int(raw_project_num) if raw_project_num.isdigit() else None
        raw_port = os.environ.get("SMTP_PORT", "587").strip()
        smtp_port = int(raw_port) if raw_port.isdigit() else 587
        raw_stale = os.environ.get("STALE_DAYS", str(DEFAULT_STALE_DAYS)).strip()
        stale_days = int(raw_stale) if raw_stale.isdigit() else DEFAULT_STALE_DAYS
        pm_handle = os.environ.get("PM_GITHUB_HANDLE", DEFAULT_PM_HANDLE).strip().lstrip("@")
        return cls(
            repo=os.environ.get("GITHUB_REPOSITORY", "").strip(),
            pm_handle=pm_handle or DEFAULT_PM_HANDLE,
            pm_email=os.environ.get("PM_EMAIL", "").strip(),
            project_owner=os.environ.get("PROJECT_OWNER", "").strip(),
            project_number=project_number,
            github_token=os.environ.get("GITHUB_TOKEN", "").strip(),
            projects_token=os.environ.get("PROJECTS_TOKEN", "").strip(),
            anthropic_api_key=os.environ.get("ANTHROPIC_API_KEY", "").strip(),
            anthropic_model=os.environ.get("ANTHROPIC_MODEL", "").strip() or DEFAULT_ANTHROPIC_MODEL,
            smtp_host=os.environ.get("SMTP_HOST", "").strip(),
            smtp_port=smtp_port,
            smtp_user=os.environ.get("SMTP_USER", "").strip(),
            smtp_password=os.environ.get("SMTP_PASSWORD", "").strip(),
            smtp_from=os.environ.get("SMTP_FROM", "").strip(),
            stale_days=stale_days,
            dry_run=dry_run,
        )


@dataclass
class RouteDecision:
    action: str  # ignore | board-report | decompose | escalate-pm | route-report | check-reports | project-sync
    agent: str = "scrum-master"
    issue_number: int | None = None
    reason: str = ""
    urgency: str = "normal"  # low | normal | high | blocker
    source_agent: str = ""
    report_status: str = ""
    tags_pm: bool = False
    labels_to_add: list[str] = field(default_factory=list)


def _contains_any_token(text: str, tokens: tuple[str, ...]) -> bool:
    lower = text.lower()
    for token in tokens:
        pattern = r"(?<![\w-])" + re.escape(token.lower()) + r"(?![\w-])"
        if re.search(pattern, lower):
            return True
    return False


def _is_bot_or_self(actor: dict[str, Any] | None, body: str) -> bool:
    if AGENT_MARKER in (body or ""):
        return True
    if not actor:
        return False
    login = str(actor.get("login", "")).lower()
    actor_type = str(actor.get("type", "")).lower()
    return actor_type == "bot" or login.endswith("[bot]")


def _is_authorized_actor(assoc: str, login: str, cfg: Config) -> bool:
    return assoc.upper() in TRUSTED_ASSOCIATIONS or login.lower() == cfg.pm_handle.lower()


def _is_authorized(event_payload: dict[str, Any], cfg: Config) -> bool:
    comment = event_payload.get("comment")
    if isinstance(comment, dict):
        assoc = str(comment.get("author_association", ""))
        login = str((comment.get("user") or {}).get("login", ""))
        return _is_authorized_actor(assoc, login, cfg)

    issue = event_payload.get("issue") or event_payload.get("pull_request")
    if isinstance(issue, dict):
        assoc = str(issue.get("author_association", ""))
        login = str((issue.get("user") or {}).get("login", ""))
        return _is_authorized_actor(assoc, login, cfg)

    sender_login = str((event_payload.get("sender") or {}).get("login", ""))
    return sender_login.lower() == cfg.pm_handle.lower()


def parse_agent_report(body: str) -> dict[str, str] | None:
    """Detect structured report-back comments from any other agent reporting to SCRUM/Agile."""
    match = re.search(r"###\s+Agent Report\s+[—-]\s+`?([a-z0-9-]+)`?", body or "", re.IGNORECASE)
    if not match:
        return None
    agent_name = match.group(1).lower()
    if agent_name in {"scrum-master", "agile-analyst"}:
        return None
    status_match = re.search(r"-\s+\*\*(?:Status|Verdict):\*\*\s+`?([a-z_]+)`?", body, re.IGNORECASE)
    status = status_match.group(1).lower() if status_match else "unknown"
    summary_match = re.search(r"-\s+\*\*Summary:\*\*\s*(.+)", body)
    questions_match = re.search(
        r"-\s+\*\*First-Principles Questions[^*]*:\*\*\s*(.+)", body, re.IGNORECASE
    )
    next_match = re.search(r"-\s+\*\*Next:\*\*\s+`?([a-z0-9-]+)`?", body, re.IGNORECASE)
    return {
        "agent": agent_name,
        "status": status,
        "next": next_match.group(1).lower() if next_match else "",
        "summary": summary_match.group(1).strip() if summary_match else "",
        "questions": questions_match.group(1).strip() if questions_match else "",
    }


def _classify_comment(body: str, issue_number: int | None) -> RouteDecision:
    report = parse_agent_report(body)
    if report:
        status = report["status"]
        if status in {"needs_clarification", "blocked"}:
            return RouteDecision(
                action="escalate-pm",
                agent="scrum-master",
                issue_number=issue_number,
                source_agent=report["agent"],
                report_status=status,
                reason=f"`{report['agent']}` reported `{status}` to SCRUM Master",
                urgency="high" if status == "blocked" else "normal",
                tags_pm=True,
                labels_to_add=["needs-pm-guidance", "agent:escalation"]
                + (["status:blocked"] if status == "blocked" else []),
            )
        if status == "changes_requested":
            return RouteDecision(
                action="route-report",
                agent="scrum-master",
                issue_number=issue_number,
                source_agent=report["agent"],
                report_status=status,
                reason=f"`{report['agent']}` requested changes — review workflow/instructions",
                urgency="normal",
                tags_pm=True,
                labels_to_add=["agent:scrum"],
            )
        return RouteDecision(
            action="route-report",
            agent="scrum-master",
            issue_number=issue_number,
            source_agent=report["agent"],
            report_status=status,
            reason=f"`{report['agent']}` reported `{status}`",
            urgency="low",
            tags_pm=status in {"pass", "done"},
        )

    if _contains_any_token(body, ESCALATE_MENTIONS):
        return RouteDecision(
            action="escalate-pm",
            agent="scrum-master",
            issue_number=issue_number,
            reason="Explicit /escalate command",
            urgency="high",
            tags_pm=True,
            labels_to_add=["needs-pm-guidance", "agent:escalation"],
        )
    if _contains_any_token(body, CHECK_REPORTS_MENTIONS):
        return RouteDecision(
            action="check-reports",
            agent="scrum-master",
            issue_number=issue_number,
            reason="Explicit /check-reports command",
            urgency="normal",
            tags_pm=False,
        )
    if _contains_any_token(body, AGILE_MENTIONS):
        return RouteDecision(
            action="decompose",
            agent="agile-analyst",
            issue_number=issue_number,
            reason="Tagged Agile Analyst to turn requirement into technical challenges",
            urgency="normal",
            tags_pm=True,
            labels_to_add=["agent:agile"],
        )
    if _contains_any_token(body, SCRUM_MENTIONS):
        return RouteDecision(
            action="board-report",
            agent="scrum-master",
            issue_number=issue_number,
            reason="Tagged SCRUM Master on board-linked issue/PR",
            urgency="normal",
            tags_pm=True,
            labels_to_add=["agent:scrum"],
        )
    return RouteDecision(action="ignore", reason="No agent mention, command, or report in comment")


def scan_ticket_comments(
    issue_number: int,
    comments: list[dict[str, Any]],
    cfg: Config,
) -> list[dict[str, Any]]:
    """Return unhandled authorized triggering comments posted after the last agent reply."""
    last_agent_idx = -1
    for idx, comment in enumerate(comments):
        if AGENT_MARKER in str(comment.get("body") or ""):
            last_agent_idx = idx

    pending: list[dict[str, Any]] = []
    for comment in comments[last_agent_idx + 1 :]:
        body = str(comment.get("body") or "")
        user = comment.get("user") or {}
        login = str(user.get("login") or "")
        if login.lower() == WORKFLOW_BOT:
            # Another agent of this repository. Only its reports count, never its commands.
            if AGENT_MARKER in body or not parse_agent_report(body):
                continue
        else:
            if _is_bot_or_self(user, body):
                continue
            if not _is_authorized_actor(str(comment.get("author_association") or ""), login, cfg):
                continue
        decision = _classify_comment(body, issue_number)
        if decision.action != "ignore":
            pending.append(
                {
                    "issue_number": issue_number,
                    "comment_id": comment.get("id"),
                    "author": login,
                    "url": comment.get("html_url") or "",
                    "body": body,
                    "decision": decision,
                }
            )
    return pending


def route_event(event_name: str, payload: dict[str, Any], cfg: Config) -> RouteDecision:
    """Map a GitHub webhook / dispatch event to the right SCRUM/Agile action."""
    if event_name == "schedule":
        return RouteDecision(
            action="board-report",
            agent="scrum-master",
            reason="Scheduled Project board health & blocker check",
            urgency="normal",
            tags_pm=False,
        )

    if event_name == "workflow_dispatch":
        inputs = payload.get("inputs") or {}
        action = str(inputs.get("action") or "board-report").strip().lower()
        raw_num = str(inputs.get("issue_number") or "").strip()
        issue_number = int(raw_num) if raw_num.isdigit() else None
        urgency = str(inputs.get("urgency") or "normal").strip().lower()
        if urgency not in {"low", "normal", "high", "blocker"}:
            urgency = "normal"
        if action not in {"board-report", "decompose", "escalate-pm", "check-reports", "project-sync"}:
            return RouteDecision(action="ignore", reason=f"Unknown dispatch action: {action}")
        agent = "agile-analyst" if action == "decompose" else "scrum-master"
        tags_pm = action in {"board-report", "escalate-pm"}
        labels = ["needs-pm-guidance"] if action == "escalate-pm" else []
        return RouteDecision(
            action=action,
            agent=agent,
            issue_number=issue_number,
            reason=str(inputs.get("reason") or f"Manual workflow dispatch: {action}").strip(),
            urgency=urgency,
            tags_pm=tags_pm,
            labels_to_add=labels,
        )

    if event_name == "issue_comment":
        if payload.get("action") != "created":
            return RouteDecision(action="ignore", reason="Only handle newly created comments")
        comment = payload.get("comment") or {}
        issue = payload.get("issue") or {}
        body = str(comment.get("body") or "")
        if _is_bot_or_self(comment.get("user"), body):
            return RouteDecision(action="ignore", reason="Ignoring bot or self-authored comment")
        if not _is_authorized(payload, cfg):
            return RouteDecision(action="ignore", reason="Comment author is not authorized to trigger agents")
        return _classify_comment(body, issue.get("number"))

    if event_name == "issues":
        issue = payload.get("issue") or {}
        action = str(payload.get("action") or "")
        issue_number = issue.get("number")
        title = str(issue.get("title") or "")
        body = str(issue.get("body") or "")
        labels = {str(lbl.get("name", "")).lower() for lbl in (issue.get("labels") or [])}
        if _is_bot_or_self(payload.get("sender"), body):
            return RouteDecision(action="ignore", reason="Ignoring bot-triggered issue event")

        if action == "labeled":
            # GitHub enforces write access to apply labels.
            label_name = str((payload.get("label") or {}).get("name", "")).lower()
            if label_name in {"agent:agile", "type:business-req"}:
                return RouteDecision(
                    action="decompose",
                    agent="agile-analyst",
                    issue_number=issue_number,
                    reason=f"Label `{label_name}` added",
                    urgency="normal",
                    tags_pm=True,
                    labels_to_add=["agent:agile"],
                )
            if label_name == "agent:scrum":
                return RouteDecision(
                    action="board-report",
                    agent="scrum-master",
                    issue_number=issue_number,
                    reason="Label `agent:scrum` added",
                    urgency="normal",
                    tags_pm=True,
                )
            if label_name in {"agent:escalation", "needs-pm-guidance", "status:blocked"}:
                return RouteDecision(
                    action="escalate-pm",
                    agent="scrum-master",
                    issue_number=issue_number,
                    reason=f"Label `{label_name}` added",
                    urgency="high" if label_name == "status:blocked" else "normal",
                    tags_pm=True,
                )
            return RouteDecision(action="ignore", reason=f"Label `{label_name}` does not trigger agents")

        if action == "opened":
            if not _is_authorized(payload, cfg):
                return RouteDecision(action="ignore", reason="Issue author is not authorized to trigger agents")
            if "type:business-req" in labels or "agent:agile" in labels:
                return RouteDecision(
                    action="decompose",
                    agent="agile-analyst",
                    issue_number=issue_number,
                    reason="New business requirement issue opened",
                    urgency="normal",
                    tags_pm=True,
                    labels_to_add=["agent:agile"],
                )
            if _contains_any_token(f"{title}\n{body}", AGILE_MENTIONS):
                return RouteDecision(
                    action="decompose",
                    agent="agile-analyst",
                    issue_number=issue_number,
                    reason="Agile Analyst tagged in new issue",
                    urgency="normal",
                    tags_pm=True,
                    labels_to_add=["agent:agile"],
                )
            if _contains_any_token(f"{title}\n{body}", SCRUM_MENTIONS):
                return RouteDecision(
                    action="board-report",
                    agent="scrum-master",
                    issue_number=issue_number,
                    reason="SCRUM Master tagged in new issue",
                    urgency="normal",
                    tags_pm=True,
                    labels_to_add=["agent:scrum"],
                )
        return RouteDecision(action="ignore", reason=f"Issue action `{action}` requires no agent run")

    if event_name == "pull_request":
        pr = payload.get("pull_request") or {}
        action = str(payload.get("action") or "")
        pr_number = pr.get("number")
        if _is_bot_or_self(payload.get("sender"), str(pr.get("body") or "")):
            return RouteDecision(action="ignore", reason="Ignoring bot PR event")
        if action == "labeled":
            label_name = str((payload.get("label") or {}).get("name", "")).lower()
            if label_name == "agent:scrum":
                return RouteDecision(
                    action="board-report",
                    agent="scrum-master",
                    issue_number=pr_number,
                    reason="Label `agent:scrum` added to PR",
                    urgency="normal",
                    tags_pm=True,
                )
            if label_name in {"needs-pm-guidance", "agent:escalation", "status:blocked"}:
                return RouteDecision(
                    action="escalate-pm",
                    agent="scrum-master",
                    issue_number=pr_number,
                    reason=f"Label `{label_name}` added to PR",
                    urgency="high" if label_name == "status:blocked" else "normal",
                    tags_pm=True,
                )
        return RouteDecision(action="ignore", reason=f"PR action `{action}` requires no agent run")

    return RouteDecision(action="ignore", reason=f"Unhandled event `{event_name}`")


def should_send_email(decision: RouteDecision, *, has_attention_items: bool = False) -> bool:
    """Decide whether an action warrants emailing the human product manager."""
    if decision.urgency in {"high", "blocker"}:
        return True
    if decision.action == "escalate-pm":
        return True
    if decision.report_status in {"needs_clarification", "blocked"}:
        return True
    if decision.action == "board-report" and decision.reason.startswith("Scheduled"):
        return has_attention_items
    return False


def detect_tala_gates(text: str) -> list[tuple[str, str]]:
    """Return TALA Health hard gates triggered by keywords in requirement text."""
    hits: list[tuple[str, str]] = []
    for gate_name, keywords, guidance in TALA_GATE_RULES:
        if _contains_any_token(text, keywords):
            hits.append((gate_name, guidance))
    return hits


def analyze_board_state(
    issues: list[dict[str, Any]],
    prs: list[dict[str, Any]],
    project_items: list[dict[str, Any]],
    *,
    stale_days: int = DEFAULT_STALE_DAYS,
    now: dt.datetime | None = None,
) -> dict[str, Any]:
    """Summarize repository and Project v2 state into attention buckets."""
    now = now or dt.datetime.now(dt.timezone.utc)
    cutoff = now - dt.timedelta(days=stale_days)

    needs_pm: list[dict[str, Any]] = []
    blocked: list[dict[str, Any]] = []
    business_reqs: list[dict[str, Any]] = []
    stale: list[dict[str, Any]] = []

    for item in issues:
        if item.get("pull_request"):
            continue
        labels = {str(lbl.get("name", "")).lower() for lbl in (item.get("labels") or [])}
        if "needs-pm-guidance" in labels or "question" in labels:
            needs_pm.append(item)
        if "status:blocked" in labels or "agent:escalation" in labels:
            blocked.append(item)
        if "type:business-req" in labels:
            business_reqs.append(item)
        updated = _parse_iso(item.get("updated_at"))
        if updated and updated < cutoff:
            stale.append(item)

    status_counts: dict[str, int] = {}
    for pitem in project_items:
        status = pitem.get("status") or "No Status"
        status_counts[status] = status_counts.get(status, 0) + 1

    return {
        "open_issues": [i for i in issues if i.get("pull_request") is None],
        "open_prs": prs,
        "needs_pm": needs_pm,
        "blocked": blocked,
        "business_reqs": business_reqs,
        "stale": stale,
        "project_items": project_items,
        "project_status_counts": status_counts,
        "stale_days": stale_days,
        "has_attention_items": bool(needs_pm or blocked or stale),
    }


def _parse_iso(raw: Any) -> dt.datetime | None:
    if not raw or not isinstance(raw, str):
        return None
    try:
        return dt.datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None


def _item_line(item: dict[str, Any]) -> str:
    num = item.get("number", "?")
    title = item.get("title", "(untitled)")
    url = item.get("html_url") or item.get("url") or ""
    return f"- #{num} [{title}]({url})" if url else f"- #{num} {title}"


def render_board_report(
    summary: dict[str, Any],
    cfg: Config,
    decision: RouteDecision,
    *,
    project_note: str = "",
) -> str:
    pm_tag = f"@{cfg.pm_handle}" if decision.tags_pm or summary["has_attention_items"] else cfg.pm_handle
    lines = [
        AGENT_MARKER,
        f"## SCRUM Master Report — {pm_tag}",
        "",
        f"- **Trigger:** {decision.reason}",
        f"- **Open issues:** {len(summary['open_issues'])} | **Open PRs:** {len(summary['open_prs'])}",
    ]
    if summary["project_status_counts"]:
        counts = ", ".join(f"{k}: {v}" for k, v in sorted(summary["project_status_counts"].items()))
        lines.append(f"- **Project board status:** {counts}")
    elif project_note:
        lines.append(f"- **Project board sync:** {project_note}")

    lines.extend(["", "### Needs PM Guidance (`needs-pm-guidance` / `question`)"])
    lines.extend(_item_line(i) for i in summary["needs_pm"][:15]) if summary["needs_pm"] else lines.append("- None open right now.")

    lines.extend(["", "### Blocked / Escalated (`status:blocked` / `agent:escalation`)"])
    lines.extend(_item_line(i) for i in summary["blocked"][:15]) if summary["blocked"] else lines.append("- None flagged.")

    lines.extend(["", "### Business Requirements Pending Decomposition (`type:business-req`)"])
    lines.extend(_item_line(i) for i in summary["business_reqs"][:15]) if summary["business_reqs"] else lines.append("- None waiting for `agile-analyst`.")

    lines.extend(["", f"### Stale Open Issues (no update in >{summary['stale_days']} days)"])
    lines.extend(_item_line(i) for i in summary["stale"][:15]) if summary["stale"] else lines.append("- None.")

    lines.extend(["", "### Open Pull Requests"])
    lines.extend(_item_line(p) for p in summary["open_prs"][:15]) if summary["open_prs"] else lines.append("- None.")

    lines.extend(
        [
            "",
            "### Recommended Next Actions (for PM guidance)",
            "- Reply with priorities or answers on any item above to unblock work.",
            "- Tag `@agile-agent` or `/decompose` on any business requirement to break it into technical challenges.",
            "- Tag `@scrum-agent` or `/escalate` when a blocker or first-principles question needs PM sign-off.",
        ]
    )
    return "\n".join(lines)


def render_decomposition_fallback(issue: dict[str, Any], cfg: Config) -> str:
    title = str(issue.get("title") or "(untitled)")
    body = str(issue.get("body") or "")
    gates = detect_tala_gates(f"{title}\n{body}")

    lines = [
        AGENT_MARKER,
        f"## Agile Analyst — Requirement Decomposition — @{cfg.pm_handle}",
        "",
        f"**Issue:** #{issue.get('number', '?')} — {title}",
        "",
        "> Deterministic mode (no `ANTHROPIC_API_KEY` set). Hard TALA Health gates were checked "
        "automatically; add `ANTHROPIC_API_KEY` to enable full LLM first-principles decomposition.",
        "",
        "### 1. Business Outcome (First Principles)",
        "- **Root problem to confirm:** What concrete clinician, hospital, or team outcome fails without this change?",
        "- **Success measure:** Define the observable result before marking anything **Ready**.",
        "",
        "### 2. Hard TALA Health Gates Detected",
    ]
    if gates:
        for name, guidance in gates:
            lines.append(f"- **{name}:** {guidance}")
    else:
        lines.append("- No gate keyword matched; still verify licensing, privacy, offline operation, and architecture boundaries.")

    lines.extend(
        [
            "",
            "### 3. Technical Challenge Checklist (Before Marking `Ready`)",
            "- [ ] Bounded context ownership & API/link contracts (`backend/`, `client/`, `central/`, `hospital_server/`).",
            "- [ ] Vertical slices (one branch, one PR per `CLAUDE.md`) with Given/When/Then acceptance criteria.",
            "- [ ] Model, dataset, threshold, or `docs/licences.md` impact confirmed.",
            "- [ ] Failure modes (offline, bad input, privacy leak) and required checks from `.claude/skills/check/SKILL.md` listed.",
            "",
            "### 4. First-Principles Questions for PM",
            f"@{cfg.pm_handle} — please confirm before `scrum-master` moves this to **Ready**:",
            "1. Who is the primary user and what existing workflow changes?",
            "2. What is explicitly **out of scope** for the first vertical slice?",
            "3. Are there any clinical, legal, licensing, or offline-hospital constraints not captured in the issue?",
        ]
    )
    return "\n".join(lines)


def render_escalation(
    decision: RouteDecision,
    cfg: Config,
    issue: dict[str, Any] | None,
    comment_body: str,
    *,
    email_sent: bool,
    email_note: str,
) -> str:
    source = decision.source_agent or decision.agent
    issue_ref = (
        f"#{issue.get('number')} {issue.get('title')}"
        if issue
        else (f"#{decision.issue_number}" if decision.issue_number else "Repository-wide")
    )
    report = parse_agent_report(comment_body) if comment_body else None
    question = (report or {}).get("questions") or decision.reason
    summary = (report or {}).get("summary") or "See linked thread context."
    email_status = "yes" if email_sent else f"no ({email_note})"

    return "\n".join(
        [
            AGENT_MARKER,
            f"### PM Guidance Needed — @{cfg.pm_handle}",
            "",
            f"- **Source agent:** `{source}`",
            f"- **Item:** {issue_ref}",
            f"- **Urgency:** `{decision.urgency}`",
            f"- **Email sent:** {email_status}",
            "",
            f"**Question / Escalation:** {question}",
            "",
            f"**Verified summary so far:** {summary}",
            "",
            "**Why this stopped (first principles):** Agents must not guess on unresolved business, clinical, legal, licensing, or foundational architectural questions.",
            "",
            "**Blocked until answered:** Work on this item waits for PM guidance. Reply here with your decision to resume.",
        ]
    )


def render_report_ack(decision: RouteDecision, cfg: Config, body: str) -> str:
    parsed = parse_agent_report(body) or {}
    source = decision.source_agent or parsed.get("agent", "agent")
    status = decision.report_status or parsed.get("status", "unknown")
    if status == "changes_requested":
        next_step = (
            f"@{cfg.pm_handle} — `{source}` requested changes. "
            "Review remarks above to tighten task scope or agent instructions."
        )
    elif status in {"done", "pass"}:
        next_step = f"@{cfg.pm_handle} — `{source}` reported `{status}`. Ready for your review or decision."
    else:
        next_step = f"`scrum-master` logged `{source}` status `{status}` and is tracking the next handoff."
    if parsed.get("next"):
        next_step += f" Proposed next agent: `{parsed['next']}`."
    return "\n".join(
        [
            AGENT_MARKER,
            f"### SCRUM Master — Received Report from `{source}`",
            "",
            f"- **Status:** `{status}`",
            f"- **Summary:** {parsed.get('summary') or 'See report above.'}",
            "",
            next_step,
        ]
    )


def render_check_reports_summary(pending: list[dict[str, Any]], cfg: Config) -> str:
    lines = [
        AGENT_MARKER,
        f"## Ticket Comment Report Check — @{cfg.pm_handle}",
        "",
        f"- **Unhandled tags / reports found:** {len(pending)}",
    ]
    if not pending:
        lines.append("- All authorized comments on open tickets have been handled.")
        return "\n".join(lines)
    lines.append("")
    for entry in pending:
        d: RouteDecision = entry["decision"]
        link = f" ({entry['url']})" if entry.get("url") else ""
        lines.append(
            f"- #{entry['issue_number']} by `@{entry['author']}` → `{d.action}` (`{d.agent}`): {d.reason}{link}"
        )
    return "\n".join(lines)


def _load_agent_system_prompt(agent_name: str) -> str:
    path = AGENTS_DIR / f"{agent_name}.md"
    if path.exists():
        return path.read_text(encoding="utf-8")
    return f"You are the {agent_name} agent for TALA Health. Think from first principles and ask the PM if unsure."


def call_anthropic(cfg: Config, agent_name: str, user_prompt: str) -> str | None:
    if not cfg.anthropic_api_key:
        return None
    payload = {
        "model": cfg.anthropic_model,
        "max_tokens": 16000,  # includes the model's thinking
        "system": _load_agent_system_prompt(agent_name),
        "messages": [{"role": "user", "content": user_prompt}],
    }
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={
            "x-api-key": cfg.anthropic_api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if data.get("stop_reason") != "end_turn":
            print(f"[warn] Incomplete answer ({data.get('stop_reason')}), using deterministic fallback", file=sys.stderr)
            return None
        blocks = data.get("content") or []
        text = "\n".join(b.get("text", "") for b in blocks if b.get("type") == "text").strip()
        if text:
            return f"{AGENT_MARKER}\n{text}"
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError) as exc:
        print(f"[warn] Anthropic API call failed, using deterministic fallback: {exc}", file=sys.stderr)
    return None


def _github_request(
    method: str,
    url: str,
    token: str,
    payload: dict[str, Any] | None = None,
) -> Any:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "tala-scrum-agents",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw) if raw else None


def fetch_repo_state(cfg: Config) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    if not cfg.repo or not cfg.github_token:
        return [], []
    base = f"https://api.github.com/repos/{cfg.repo}"
    issues = _github_request("GET", f"{base}/issues?state=open&per_page=100", cfg.github_token) or []
    prs = _github_request("GET", f"{base}/pulls?state=open&per_page=50", cfg.github_token) or []
    return issues, prs


def fetch_issue(cfg: Config, issue_number: int) -> dict[str, Any] | None:
    if not cfg.repo or not cfg.github_token:
        return None
    return _github_request("GET", f"https://api.github.com/repos/{cfg.repo}/issues/{issue_number}", cfg.github_token)


def fetch_issue_comments(cfg: Config, issue_number: int) -> list[dict[str, Any]]:
    if not cfg.repo or not cfg.github_token:
        return []
    url = f"https://api.github.com/repos/{cfg.repo}/issues/{issue_number}/comments?per_page=100"
    comments: list[dict[str, Any]] = []
    page = 1
    while True:  # oldest first: the comments to handle are on the last page
        batch = _github_request("GET", f"{url}&page={page}", cfg.github_token) or []
        comments.extend(batch)
        if len(batch) < 100:
            return comments
        page += 1


def fetch_project_v2_items(cfg: Config) -> tuple[list[dict[str, Any]], str]:
    token = cfg.projects_token or cfg.github_token
    if not (cfg.project_owner and cfg.project_number and token):
        return [], "Configure `PROJECT_OWNER`, `PROJECT_NUMBER`, and `PROJECTS_TOKEN` to sync Project v2 fields."

    query = """
    query($owner: String!, $number: Int!) {
      user(login: $owner) {
        projectV2(number: $number) {
          id title
          items(first: 100) {
            nodes {
              id
              fieldValues(first: 10) {
                nodes {
                  ... on ProjectV2ItemFieldSingleSelectValue { name field { ... on ProjectV2SingleSelectField { name } } }
                }
              }
              content {
                ... on Issue { number title url state }
                ... on PullRequest { number title url state }
                ... on DraftIssue { title }
              }
            }
          }
        }
      }
      organization(login: $owner) {
        projectV2(number: $number) {
          id title
          items(first: 100) {
            nodes {
              id
              fieldValues(first: 10) {
                nodes {
                  ... on ProjectV2ItemFieldSingleSelectValue { name field { ... on ProjectV2SingleSelectField { name } } }
                }
              }
              content {
                ... on Issue { number title url state }
                ... on PullRequest { number title url state }
                ... on DraftIssue { title }
              }
            }
          }
        }
      }
    }
    """
    try:
        res = _github_request(
            "POST",
            "https://api.github.com/graphql",
            token,
            {"query": query, "variables": {"owner": cfg.project_owner, "number": cfg.project_number}},
        )
    except urllib.error.URLError as exc:
        return [], f"Project v2 GraphQL request failed: {exc}"

    data = (res or {}).get("data") or {}
    project = (data.get("user") or {}).get("projectV2") or (data.get("organization") or {}).get("projectV2")
    if not project:
        return [], "Project v2 not accessible (ensure `PROJECTS_TOKEN` has `project` / `read:project` scope)."

    parsed: list[dict[str, Any]] = []
    for node in (project.get("items") or {}).get("nodes") or []:
        content = node.get("content") or {}
        status = ""
        for fv in (node.get("fieldValues") or {}).get("nodes") or []:
            fname = ((fv.get("field") or {}).get("name") or "").lower()
            if fname == "status":
                status = fv.get("name") or ""
        parsed.append(
            {
                "id": node.get("id"),
                "title": content.get("title") or "(draft)",
                "number": content.get("number"),
                "url": content.get("url") or "",
                "state": content.get("state") or "",
                "status": status,
            }
        )
    return parsed, f"Synced {len(parsed)} items from Project #{cfg.project_number} ({project.get('title', '')})."


def ensure_and_add_labels(cfg: Config, issue_number: int, labels: list[str]) -> None:
    if not labels or cfg.dry_run or not (cfg.repo and cfg.github_token):
        return
    base = f"https://api.github.com/repos/{cfg.repo}"
    for name in labels:
        color, desc = WORKFLOW_LABELS.get(name, ("ededed", "Agent workflow label"))
        try:
            _github_request(
                "POST",
                f"{base}/labels",
                cfg.github_token,
                {"name": name, "color": color, "description": desc},
            )
        except urllib.error.HTTPError as exc:
            if exc.code not in {403, 422}:
                print(f"[warn] Could not ensure label {name}: {exc}", file=sys.stderr)
    _github_request("POST", f"{base}/issues/{issue_number}/labels", cfg.github_token, {"labels": labels})


def post_comment(cfg: Config, issue_number: int, body: str) -> None:
    if cfg.dry_run:
        print(f"[dry-run] Would comment on #{issue_number}:\n{body}\n")
        return
    if not (cfg.repo and cfg.github_token):
        print(f"[skip] Missing repo/token; planned comment for #{issue_number}:\n{body}\n")
        return
    url = f"https://api.github.com/repos/{cfg.repo}/issues/{issue_number}/comments"
    _github_request("POST", url, cfg.github_token, {"body": body})


def build_email_message(cfg: Config, subject: str, body: str) -> EmailMessage:
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = cfg.smtp_from or cfg.smtp_user or "tala-scrum-agent@localhost"
    msg["To"] = cfg.pm_email
    msg.set_content(body)
    return msg


def send_pm_email(cfg: Config, subject: str, body: str) -> tuple[bool, str]:
    if not cfg.pm_email:
        return False, "PM_EMAIL not configured"
    if not (cfg.smtp_host and cfg.smtp_user and cfg.smtp_password):
        return False, "SMTP secrets not configured"
    if cfg.dry_run:
        print(f"[dry-run] Would email {cfg.pm_email}: {subject}\n{body}\n")
        return True, "dry-run"

    msg = build_email_message(cfg, subject, body)
    context = ssl.create_default_context()
    try:
        if cfg.smtp_port == 465:
            with smtplib.SMTP_SSL(cfg.smtp_host, cfg.smtp_port, context=context, timeout=20) as server:
                server.login(cfg.smtp_user, cfg.smtp_password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(cfg.smtp_host, cfg.smtp_port, timeout=20) as server:
                server.starttls(context=context)
                server.login(cfg.smtp_user, cfg.smtp_password)
                server.send_message(msg)
        return True, "sent"
    except (OSError, smtplib.SMTPException) as exc:
        print(f"[warn] Email escalation failed: {exc}", file=sys.stderr)
        return False, f"SMTP error: {exc}"


def _write_step_summary(markdown: str) -> None:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY", "").strip()
    if not summary_path:
        return
    try:
        with open(summary_path, "a", encoding="utf-8") as fh:
            fh.write(markdown + "\n")
    except OSError as exc:
        print(f"[warn] Could not write GITHUB_STEP_SUMMARY: {exc}", file=sys.stderr)


def run_check_reports(cfg: Config, issue_number: int | None = None) -> int:
    """Find the unhandled tags and reports, then handle each one on its ticket."""
    targets: list[int]
    if issue_number is not None:
        targets = [issue_number]
    else:
        issues, _ = fetch_repo_state(cfg)
        targets = [int(i["number"]) for i in issues if i.get("number")]

    pending: list[dict[str, Any]] = []
    for num in targets:
        comments = fetch_issue_comments(cfg, num)
        found = [e for e in scan_ticket_comments(num, comments, cfg) if e["decision"].action != "check-reports"]
        # Asked twice for the same thing: answer once, to the latest.
        latest = {(e["decision"].action, e["decision"].source_agent): e for e in found}
        pending.extend(latest.values())

    summary_md = render_check_reports_summary(pending, cfg)
    print(summary_md)
    _write_step_summary(summary_md)
    failures = 0
    for entry in pending:
        try:
            run_decision(entry["decision"], cfg, fetch_issue(cfg, entry["issue_number"]), entry["body"])
        except urllib.error.URLError as exc:  # one ticket must not stop the others
            failures += 1
            print(f"[error] #{entry['issue_number']} was not handled: {exc}", file=sys.stderr)
    return 1 if failures else 0


def run_event(event_name: str, payload: dict[str, Any], cfg: Config) -> int:
    decision = route_event(event_name, payload, cfg)
    print(f"[route] event={event_name} action={decision.action} agent={decision.agent} reason={decision.reason}")
    if decision.action == "ignore":
        _write_step_summary(f"Skipped (`{event_name}`): {decision.reason}")
        return 0

    if decision.action == "check-reports":
        return run_check_reports(cfg, decision.issue_number)

    comment_body = str((payload.get("comment") or {}).get("body") or "")
    issue: dict[str, Any] | None = payload.get("issue") or payload.get("pull_request")
    if decision.issue_number and not issue:
        issue = fetch_issue(cfg, decision.issue_number)

    # The weekday run also picks up what no event announced.
    checked = run_check_reports(cfg) if event_name == "schedule" else 0
    return run_decision(decision, cfg, issue, comment_body) or checked


def run_decision(decision: RouteDecision, cfg: Config, issue: dict[str, Any] | None, comment_body: str) -> int:
    email_sent = False
    email_note = "not required"

    if decision.action in {"board-report", "project-sync"}:
        issues, prs = fetch_repo_state(cfg)
        project_items, project_note = fetch_project_v2_items(cfg)
        summary = analyze_board_state(issues, prs, project_items, stale_days=cfg.stale_days)
        response_md = render_board_report(summary, cfg, decision, project_note=project_note)
        if should_send_email(decision, has_attention_items=summary["has_attention_items"]):
            email_sent, email_note = send_pm_email(
                cfg,
                f"[TALA Health] SCRUM Board Digest ({len(summary['needs_pm'])} PM, {len(summary['blocked'])} blocked)",
                response_md,
            )
            if not email_sent:
                print(f"[info] Board digest email skipped: {email_note}")
        if decision.issue_number:
            ensure_and_add_labels(cfg, decision.issue_number, decision.labels_to_add)
            post_comment(cfg, decision.issue_number, response_md)
        elif cfg.dry_run:
            print(f"[dry-run] Board report:\n{response_md}\n")
        _write_step_summary(response_md)
        return 0

    if decision.action == "decompose":
        target_issue = issue or {"number": decision.issue_number, "title": decision.reason, "body": comment_body}
        prompt = (
            f"Decompose this TALA Health business requirement into technical challenges, "
            f"vertical slices with Given/When/Then criteria, hard gate checks, and "
            f"first-principles questions for @{cfg.pm_handle}.\n\n"
            f"Issue #{target_issue.get('number')}: {target_issue.get('title')}\n\n"
            f"{target_issue.get('body') or ''}\n\nTrigger comment:\n{comment_body}"
        )
        llm_md = call_anthropic(cfg, "agile-analyst", prompt)
        response_md = llm_md or render_decomposition_fallback(target_issue, cfg)
        if decision.issue_number:
            ensure_and_add_labels(cfg, decision.issue_number, decision.labels_to_add)
            post_comment(cfg, decision.issue_number, response_md)
        _write_step_summary(response_md)
        return 0

    if decision.action == "escalate-pm":
        if should_send_email(decision):
            subject_ref = f"#{decision.issue_number}" if decision.issue_number else cfg.repo
            email_body = render_escalation(
                decision,
                cfg,
                issue,
                comment_body,
                email_sent=False,
                email_note="sending now",
            )
            email_sent, email_note = send_pm_email(
                cfg,
                f"[TALA Health][{decision.urgency.upper()}] PM guidance needed ({subject_ref})",
                email_body,
            )
        response_md = render_escalation(
            decision,
            cfg,
            issue,
            comment_body,
            email_sent=email_sent,
            email_note=email_note,
        )
        if decision.issue_number:
            ensure_and_add_labels(cfg, decision.issue_number, decision.labels_to_add)
            post_comment(cfg, decision.issue_number, response_md)
        _write_step_summary(response_md)
        return 0

    if decision.action == "route-report":
        response_md = render_report_ack(decision, cfg, comment_body)
        if decision.issue_number:
            ensure_and_add_labels(cfg, decision.issue_number, decision.labels_to_add)
            post_comment(cfg, decision.issue_number, response_md)
        _write_step_summary(response_md)
        return 0

    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run TALA Health SCRUM & Agile agentic workflow.")
    parser.add_argument("--event-name", default=os.environ.get("GITHUB_EVENT_NAME", ""))
    parser.add_argument("--event-file", default=os.environ.get("GITHUB_EVENT_PATH", ""))
    parser.add_argument("--mode", choices=["report", "decompose", "escalate-pm", "check-reports"], default="")
    parser.add_argument("--issue-number", type=int, default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    cfg = Config.from_env(dry_run=args.dry_run)
    if args.mode:
        if not (cfg.repo and cfg.github_token):
            # Going on would report an empty board as if it were true.
            print("Set GITHUB_REPOSITORY and GITHUB_TOKEN, or read the tickets with `gh`.", file=sys.stderr)
            return 2
        event_name = "workflow_dispatch"
        payload = {
            "inputs": {
                "action": "board-report" if args.mode == "report" else args.mode,
                "issue_number": str(args.issue_number or ""),
                "reason": f"CLI --mode {args.mode}",
            }
        }
    else:
        event_name = args.event_name
        payload = {}
        if args.event_file and Path(args.event_file).exists():
            payload = json.loads(Path(args.event_file).read_text(encoding="utf-8"))
    return run_event(event_name, payload, cfg)


if __name__ == "__main__":
    raise SystemExit(main())
