"""Unit tests for TALA Health's SCRUM & Agile agentic workflow (stdlib only)."""

from __future__ import annotations

import datetime as dt
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

AGENTS_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = AGENTS_SCRIPTS_DIR.parents[1]
if str(AGENTS_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(AGENTS_SCRIPTS_DIR))

import scrum_workflow as sw  # noqa: E402


class ScrumWorkflowRoutingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = sw.Config(repo="ANORAK-MATTFLY/tala-health", pm_handle="ANORAK-MATTFLY", dry_run=True)

    def test_ignores_self_marker_and_bot_comments(self) -> None:
        payload_self = {
            "action": "created",
            "issue": {"number": 12},
            "comment": {
                "body": f"{sw.AGENT_MARKER}\n@scrum-agent please report",
                "author_association": "OWNER",
                "user": {"login": "ANORAK-MATTFLY", "type": "User"},
            },
        }
        payload_bot = {
            "action": "created",
            "issue": {"number": 12},
            "comment": {
                "body": "@scrum-agent",
                "author_association": "NONE",
                "user": {"login": "github-actions[bot]", "type": "Bot"},
            },
        }
        self.assertEqual(sw.route_event("issue_comment", payload_self, self.cfg).action, "ignore")
        self.assertEqual(sw.route_event("issue_comment", payload_bot, self.cfg).action, "ignore")

    def test_blocks_untrusted_comment_author_on_public_repo(self) -> None:
        payload = {
            "action": "created",
            "issue": {"number": 15},
            "comment": {
                "body": "@scrum-agent /escalate",
                "author_association": "NONE",
                "user": {"login": "stranger", "type": "User"},
            },
        }
        decision = sw.route_event("issue_comment", payload, self.cfg)
        self.assertEqual(decision.action, "ignore")
        self.assertIn("not authorized", decision.reason)

    def test_routes_scrum_agile_and_check_report_mentions(self) -> None:
        def comment_event(body: str) -> dict:
            return {
                "action": "created",
                "issue": {"number": 42},
                "comment": {
                    "body": body,
                    "author_association": "OWNER",
                    "user": {"login": "ANORAK-MATTFLY", "type": "User"},
                },
            }

        scrum = sw.route_event("issue_comment", comment_event("Hey @scrum-agent give me a status"), self.cfg)
        self.assertEqual(scrum.action, "board-report")
        self.assertEqual(scrum.agent, "scrum-master")
        self.assertTrue(scrum.tags_pm)

        agile = sw.route_event("issue_comment", comment_event("/decompose this requirement"), self.cfg)
        self.assertEqual(agile.action, "decompose")
        self.assertEqual(agile.agent, "agile-analyst")
        self.assertIn("agent:agile", agile.labels_to_add)

        check = sw.route_event("issue_comment", comment_event("/check-reports"), self.cfg)
        self.assertEqual(check.action, "check-reports")

        esc = sw.route_event("issue_comment", comment_event("Need /escalate on licence question"), self.cfg)
        self.assertEqual(esc.action, "escalate-pm")
        self.assertEqual(esc.urgency, "high")
        self.assertTrue(sw.should_send_email(esc))

    def test_collaborator_labeling_external_issue_is_allowed(self) -> None:
        payload = {
            "action": "labeled",
            "sender": {"login": "ANORAK-MATTFLY", "type": "User"},
            "label": {"name": "type:business-req"},
            "issue": {"number": 99, "author_association": "NONE", "title": "Need monthly report", "body": ""},
        }
        decision = sw.route_event("issues", payload, self.cfg)
        self.assertEqual(decision.action, "decompose")
        self.assertEqual(decision.agent, "agile-analyst")

    def test_untrusted_opened_issue_is_ignored(self) -> None:
        payload = {
            "action": "opened",
            "sender": {"login": "stranger", "type": "User"},
            "issue": {
                "number": 100,
                "author_association": "NONE",
                "title": "Req",
                "body": "@agile-agent",
                "labels": [{"name": "type:business-req"}],
            },
        }
        self.assertEqual(sw.route_event("issues", payload, self.cfg).action, "ignore")

    def test_routes_structured_agent_reports_to_scrum(self) -> None:
        body_clarify = (
            "### Agent Report — `code-reviewer`\n"
            "- **Status:** `needs_clarification`\n"
            "- **Summary:** Unclear whether offline cache should survive logout.\n"
            "- **First-Principles Questions:** Should results persist across user sessions?\n"
        )
        payload = {
            "action": "created",
            "issue": {"number": 77},
            "comment": {
                "body": body_clarify,
                "author_association": "COLLABORATOR",
                "user": {"login": "dev", "type": "User"},
            },
        }
        decision = sw.route_event("issue_comment", payload, self.cfg)
        self.assertEqual(decision.action, "escalate-pm")
        self.assertEqual(decision.source_agent, "code-reviewer")
        self.assertIn("needs-pm-guidance", decision.labels_to_add)
        self.assertTrue(sw.should_send_email(decision))

        body_changes = (
            "### Agent Report — `code-reviewer`\n"
            "- **Verdict:** `changes_requested`\n"
            "- **Summary:** Missing migration parity check.\n"
        )
        payload["comment"]["body"] = body_changes
        d2 = sw.route_event("issue_comment", payload, self.cfg)
        self.assertEqual(d2.action, "route-report")
        self.assertTrue(d2.tags_pm)


class CommentScannerTests(unittest.TestCase):
    def test_scans_only_unhandled_comments_after_last_agent_reply(self) -> None:
        cfg = sw.Config(pm_handle="ANORAK-MATTFLY")
        comments = [
            {
                "id": 1,
                "body": "@scrum-agent old request",
                "author_association": "OWNER",
                "user": {"login": "ANORAK-MATTFLY", "type": "User"},
            },
            {
                "id": 2,
                "body": f"{sw.AGENT_MARKER}\nHandled already",
                "author_association": "NONE",
                "user": {"login": "github-actions[bot]", "type": "Bot"},
            },
            {
                "id": 3,
                "body": "@agile-agent please ignore stranger",
                "author_association": "NONE",
                "user": {"login": "external", "type": "User"},
            },
            {
                "id": 4,
                "body": "### Agent Report — `coding-agent`\n- **Status:** `blocked`\n- **Summary:** API schema missing\n",
                "author_association": "COLLABORATOR",
                "user": {"login": "dev", "type": "User"},
                "html_url": "https://example.com/comment/4",
            },
        ]
        pending = sw.scan_ticket_comments(42, comments, cfg)
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0]["comment_id"], 4)
        self.assertEqual(pending[0]["decision"].action, "escalate-pm")
        summary = sw.render_check_reports_summary(pending, cfg)
        self.assertIn("Unhandled tags / reports found:** 1", summary)
        self.assertIn("#42", summary)


class CooperationTests(unittest.TestCase):
    """Reports of the other agents, which GitHub does not announce when a workflow posts them."""

    cfg = sw.Config(repo="team/repo", github_token="t", pm_handle="pm")

    def comment(self, body: str, login: str = sw.WORKFLOW_BOT, kind: str = "Bot") -> dict:
        return {"id": 1, "body": body, "author_association": "NONE", "user": {"login": login, "type": kind}}

    report = (
        "### Agent Report — `coding`\n- **Status:** `done`\n- **Summary:** Built.\n- **Next:** `code-review`\n"
    )

    def test_accepts_reports_from_own_workflows_only(self) -> None:
        def found(comment: dict) -> int:
            return len(sw.scan_ticket_comments(5, [comment], self.cfg))

        self.assertEqual(found(self.comment(self.report)), 1)
        self.assertEqual(found(self.comment(self.report, login="other-app[bot]")), 0)
        self.assertEqual(found(self.comment(self.report, login="stranger", kind="User")), 0)
        self.assertEqual(found(self.comment("/escalate")), 0)
        self.assertEqual(found(self.comment(sw.AGENT_MARKER + self.report)), 0)

    def check(self, comments: list[dict]) -> tuple[int, list[str]]:
        posted: list[str] = []
        with (
            mock.patch.object(sw, "fetch_issue_comments", return_value=comments),
            mock.patch.object(sw, "fetch_issue", return_value={"number": 5, "title": "T"}),
            mock.patch.object(sw, "ensure_and_add_labels"),
            mock.patch.object(sw, "post_comment", side_effect=lambda cfg, number, body: posted.append(body)),
        ):
            return sw.run_check_reports(self.cfg, 5), posted

    def test_check_reports_answers_each_report_once(self) -> None:
        code, posted = self.check([self.comment(self.report), self.comment(self.report)])
        self.assertEqual(code, 0)
        self.assertEqual(len(posted), 1)
        self.assertIn("Proposed next agent: `code-review`", posted[0])
        self.assertEqual(self.check([self.comment(self.report), self.comment(posted[0])])[1], [])

    def test_check_reports_command_does_not_call_itself(self) -> None:
        payload = self.comment("/check-reports", login="pm", kind="User")
        self.assertEqual(self.check([payload]), (0, []))

    def test_local_run_without_token_does_not_report_an_empty_board(self) -> None:
        with mock.patch.dict(sw.os.environ, {"GITHUB_TOKEN": "", "GITHUB_REPOSITORY": ""}):
            self.assertEqual(sw.main(["--mode", "report", "--dry-run"]), 2)

    def test_every_other_agent_knows_how_to_report(self) -> None:
        for path in (REPO_ROOT / ".claude" / "agents").glob("*.md"):
            if path.stem not in {"scrum-master", "agile-analyst"}:
                self.assertIn("project-report", path.read_text(encoding="utf-8"), path.name)


class ModelAnswerTests(unittest.TestCase):
    def answer(self, stop_reason: str) -> str | None:
        response = mock.MagicMock()
        response.__enter__.return_value.read.return_value = (
            '{"stop_reason": "%s", "content": [{"type": "text", "text": "Brief"}]}' % stop_reason
        ).encode()
        with mock.patch.object(sw.urllib.request, "urlopen", return_value=response):
            return sw.call_anthropic(sw.Config(anthropic_api_key="k"), "agile-analyst", "x")

    def test_incomplete_answer_is_not_posted(self) -> None:
        self.assertIn("Brief", self.answer("end_turn") or "")
        self.assertIsNone(self.answer("max_tokens"))
        self.assertIsNone(self.answer("refusal"))


class BoardAndEmailTests(unittest.TestCase):
    def test_gate_detection_and_decomposition_fallback(self) -> None:
        cfg = sw.Config(pm_handle="ANORAK-MATTFLY")
        issue = {
            "number": 43,
            "title": "Send each hospital a monthly report",
            "body": "Show Mammo-CLIP cancer score threshold in plain French UI offline for patient exams.",
        }
        gates = {name for name, _ in sw.detect_tala_gates(issue["title"] + " " + issue["body"])}
        self.assertTrue(any("Licensing" in g for g in gates))
        self.assertTrue(any("Clinical safety" in g for g in gates))
        self.assertTrue(any("Patient privacy" in g for g in gates))
        self.assertTrue(any("French" in g for g in gates))
        self.assertTrue(any("Offline-first" in g for g in gates))

        md = sw.render_decomposition_fallback(issue, cfg)
        self.assertIn(sw.AGENT_MARKER, md)
        self.assertIn("@ANORAK-MATTFLY", md)
        self.assertIn("First-Principles Questions for PM", md)

    def test_board_summary_and_scheduled_email_policy(self) -> None:
        now = dt.datetime(2026, 12, 28, 9, 0, tzinfo=dt.timezone.utc)
        issues = [
            {
                "number": 1,
                "title": "Pilot hospital",
                "html_url": "https://example.com/1",
                "labels": [{"name": "question"}],
                "updated_at": "2026-12-01T00:00:00Z",
            },
            {
                "number": 2,
                "title": "PR item should be skipped",
                "pull_request": {},
                "labels": [{"name": "status:blocked"}],
                "updated_at": "2026-12-27T00:00:00Z",
            },
        ]
        summary = sw.analyze_board_state(issues, [], [{"status": "Backlog"}], stale_days=7, now=now)
        self.assertEqual(len(summary["open_issues"]), 1)
        self.assertEqual(len(summary["needs_pm"]), 1)
        self.assertEqual(len(summary["stale"]), 1)
        self.assertTrue(summary["has_attention_items"])

        sched = sw.route_event("schedule", {}, sw.Config())
        self.assertTrue(sw.should_send_email(sched, has_attention_items=True))
        self.assertFalse(sw.should_send_email(sched, has_attention_items=False))

    def test_email_skips_gracefully_without_secrets(self) -> None:
        cfg = sw.Config(pm_handle="ANORAK-MATTFLY", pm_email="", smtp_host="")
        ok, note = sw.send_pm_email(cfg, "Test", "Body")
        self.assertFalse(ok)
        self.assertIn("PM_EMAIL", note)

        cfg_no_smtp = sw.Config(pm_handle="ANORAK-MATTFLY", pm_email="pm@example.com")
        ok2, note2 = sw.send_pm_email(cfg_no_smtp, "Test", "Body")
        self.assertFalse(ok2)
        self.assertIn("SMTP", note2)

        msg = sw.build_email_message(cfg_no_smtp, "Subject", "Hello PM")
        self.assertEqual(msg["To"], "pm@example.com")
        self.assertEqual(msg["Subject"], "Subject")


class RepoContractTests(unittest.TestCase):
    def test_workflow_uses_only_triggers_that_github_actions_accepts(self) -> None:
        # One unknown trigger and GitHub refuses the whole file.
        text = (REPO_ROOT / ".github" / "workflows" / "scrum-agents.yml").read_text(encoding="utf-8")
        block = re.search(r"^on:\n(.*?)^\S", text, re.MULTILINE | re.DOTALL)
        assert block
        triggers = set(re.findall(r"^  (\w+):", block.group(1), re.MULTILINE))
        self.assertEqual(triggers, {"issues", "issue_comment", "pull_request", "schedule", "workflow_dispatch"})

    def test_agent_and_skill_files_have_frontmatter_and_first_principles(self) -> None:
        for agent_file in ("scrum-master.md", "agile-analyst.md"):
            text = (REPO_ROOT / ".claude" / "agents" / agent_file).read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), agent_file)
            self.assertIn("name:", text, agent_file)
            self.assertIn("description:", text, agent_file)
            self.assertIn("First-Principles", text, agent_file)
            self.assertIn("PM", text, agent_file)

        for skill_name in ("scrum", "project-report", "check-ticket-reports"):
            text = (REPO_ROOT / ".claude" / "skills" / skill_name / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), skill_name)
            self.assertIn("name:", text, skill_name)
            self.assertIn("description:", text, skill_name)

        self.assertTrue((REPO_ROOT / ".github" / "workflows" / "scrum-agents.yml").exists())
        self.assertTrue((REPO_ROOT / ".github" / "ISSUE_TEMPLATE" / "business-requirement.yml").exists())
        self.assertTrue((REPO_ROOT / ".github" / "ISSUE_TEMPLATE" / "agent-escalation.yml").exists())
        self.assertTrue((REPO_ROOT / "docs" / "agentic-workflow.md").exists())


if __name__ == "__main__":
    unittest.main()
