#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import importlib.util
import tempfile
import unittest
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parents[1]
COMM_PATH = SCRIPT_DIR / "comm.py"

spec = importlib.util.spec_from_file_location("trellis_comm", COMM_PATH)
comm = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(comm)


class CommReadLatestMessageTest(unittest.TestCase):
    def write_comm_file(self, content: str) -> Path:
        task_dir = Path(tempfile.mkdtemp())
        (task_dir / "review-comm.md").write_text(content, encoding="utf-8")
        return task_dir

    def test_reads_markdown_heading_message_blocks(self):
        task_dir = self.write_comm_file(
            """# Agent 协作通信记录

- **Status**: `TESTING`

### ---- Agent-Dev START @ 2026-06-08 12:00:00 ----

**操作**: 完成开发

**说明**:
已完成 3D 模式修改。

### ---- Agent-Dev END ----

**Status 更新**: DEVELOPING → TESTING
"""
        )

        result = comm.read_latest_message(task_dir, "Agent-Dev")

        self.assertEqual(result["agent"], "Agent-Dev")
        self.assertEqual(result["status"], "TESTING")
        self.assertIn("已完成 3D 模式修改", result["content"])

    def test_reads_plain_message_blocks_and_filters_latest_agent(self):
        task_dir = self.write_comm_file(
            """# Agent 协作通信记录

- **Status**: `FIXING`

---- Agent-Dev START @ 2026-06-08 12:00:00 ----

**操作**: 初次开发

---- Agent-Dev END ----

---- Agent-Test START @ 2026-06-08 12:10:00 ----

**操作**: 验收失败

---- Agent-Test END ----
"""
        )

        result = comm.read_latest_message(task_dir, "Agent-Test")

        self.assertEqual(result["agent"], "Agent-Test")
        self.assertEqual(result["status"], "FIXING")
        self.assertIn("验收失败", result["content"])


if __name__ == "__main__":
    unittest.main()
