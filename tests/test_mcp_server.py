import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def test_check_plan_over_stdio(tmp_path):
    plans = tmp_path / "plans"
    plans.mkdir()
    fixture = Path(__file__).resolve().parents[1] / "fixtures" / "plan.json"
    (plans / "sample.json").write_bytes(fixture.read_bytes())
    (plans / "clean.json").write_text(json.dumps({"resource_changes": []}))
    (plans / "broken.json").write_text('{"secret":"private-value"')
    (plans / "escape.json").symlink_to(fixture)
    (plans / "oversized.json").write_bytes(b" " * (10 * 1024 * 1024 + 1))

    async def exercise():
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "mcp_server"],
            env={"HAVEN_PLAN_DIR": str(plans)},
        )
        async with stdio_client(params) as (reader, writer):
            async with ClientSession(reader, writer) as client:
                await client.initialize()
                tools = await client.list_tools()
                assert [tool.name for tool in tools.tools] == ["check_plan"]

                async def check(path):
                    return await client.call_tool("check_plan", {"plan_path": str(path)})

                result = await check(plans / "sample.json")
                assert not result.isError
                assert result.structuredContent == {
                    "missing_addresses": [
                        "aws_lambda_function.mls_feed_sync",
                        "aws_s3_bucket.listing_media",
                        "aws_s3_bucket.scratch",
                    ]
                }
                clean = await check(plans / "clean.json")
                assert not clean.isError
                assert clean.structuredContent == {"missing_addresses": []}

                for name in ("../outside.json", "escape.json", "broken.json", "oversized.json"):
                    error = await check(plans / name)
                    assert error.isError
                    assert "private-value" not in str(error.content)
                    assert str(tmp_path) not in str(error.content)

    (tmp_path / "outside.json").write_bytes(fixture.read_bytes())
    asyncio.run(asyncio.wait_for(exercise(), timeout=30))
