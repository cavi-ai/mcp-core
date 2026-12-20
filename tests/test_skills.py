import sys
import unittest
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters
from mcp.extensions.skills.client import SkillsClientExtension

from cavi_mcp_core.server import Server

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class SkillTests(unittest.IsolatedAsyncioTestCase):
    async def test_skills_are_opt_in(self):
        async with Client(Server("plain")) as client:
            self.assertNotIn(
                SkillsClientExtension.identifier, client.server_capabilities.extensions or {}
            )

    async def test_status_skill_over_stdio(self):
        server = StdioServerParameters(
            command=sys.executable, args=[str(EXAMPLES / "status_server.py")]
        )
        async with Client(server, extensions=[SkillsClientExtension()]) as client:
            self.assertEqual(client.protocol_version, "2026-07-28")
            api = client.extension(SkillsClientExtension)
            [entry] = (await api.list_skills()).skills
            self.assertEqual(entry.uri, "skill://check-status/SKILL.md")
            self.assertEqual((await api.get_skill(entry.uri)).skill, entry)
            for path in ("SKILL.md", "references/readiness.md"):
                file = await api.read_file(entry, path)
                self.assertEqual(
                    file.content, (EXAMPLES / "skills" / "check-status" / path).read_bytes()
                )
            self.assertEqual(
                (await client.call_tool("status", {})).structured_content, {"ready": True}
            )
