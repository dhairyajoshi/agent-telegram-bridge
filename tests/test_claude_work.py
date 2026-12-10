import asyncio
import os
import unittest
from unittest import mock

import bridge
import claude_sessions
from backends import claude, load_backend


class FakeClient:
    def __init__(self, options):
        self.options = options

    async def connect(self):
        pass


def client_env(backend_name):
    async def run():
        session = await load_backend(backend_name).open_session(
            cwd="/tmp", model="m", ask_permission=None,
        )
        return (await session._ensure_client()).options.env

    with mock.patch.object(claude, "ClaudeSDKClient", FakeClient):
        return asyncio.run(run())


class ClaudeWorkTest(unittest.TestCase):
    def test_work_backend_uses_work_config_dir(self):
        self.assertEqual(
            client_env("claude-work"),
            {"CLAUDE_CONFIG_DIR": os.path.expanduser("~/.claude-work")},
        )

    def test_personal_backend_leaves_env_alone(self):
        self.assertEqual(client_env("claude"), {})

    def test_work_backend_is_selectable(self):
        self.assertIn("claude-work", bridge.KNOWN_BACKENDS)
        self.assertEqual(load_backend("claude-work").name, "claude-work")

    def test_transcripts_are_read_per_account(self):
        self.assertTrue(claude_sessions.project_dir("/x", "claude").startswith(
            os.path.expanduser("~/.claude/projects/")))
        self.assertTrue(claude_sessions.project_dir("/x", "claude-work").startswith(
            os.path.expanduser("~/.claude-work/projects/")))

    def test_cwd_encoding_matches_cli(self):
        self.assertEqual(claude_sessions.encode_cwd("/nope/my_app/.x"), "-nope-my-app--x")


if __name__ == "__main__":
    unittest.main()
