#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agent Communication Manager
管理双 Agent 模式下的通信文件
"""

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

# Add common to path
sys.path.insert(0, str(Path(__file__).parent))
from common.paths import get_repo_root
from common.log import log_success, log_error, log_info, log_warn


def get_trellis_root():
    """获取 trellis 根目录"""
    return get_repo_root() / ".trellis"


def get_comm_file(task_dir: Path) -> Path:
    """获取通信文件路径"""
    return task_dir / "review-comm.md"


def parse_status(content: str) -> Optional[str]:
    """从通信文件中解析当前状态"""
    match = re.search(r'\*\*Status\*\*:\s*`?(\w+)`?', content)
    return match.group(1) if match else None


def parse_last_agent(content: str) -> Optional[str]:
    """解析最后更新的 Agent"""
    matches = re.findall(r'----\s*(Agent-\w+)\s+START', content)
    return matches[-1] if matches else None


def write_message(
    task_dir: Path,
    agent_id: str,
    operation: str,
    content: Dict[str, Any],
    new_status: str,
    old_status: Optional[str] = None
) -> None:
    """写入 Agent 消息到通信文件"""
    comm_file = get_comm_file(task_dir)
    
    if not comm_file.exists():
        log_error(f"通信文件不存在: {comm_file}")
        sys.exit(1)
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 构建消息
    message = f"\n\n### ---- {agent_id} START @ {timestamp} ----\n\n"
    message += f"**操作**: {operation}\n\n"
    
    # 添加内容
    for key, value in content.items():
        message += f"**{key}**:\n"
        if isinstance(value, list):
            for item in value:
                message += f"- {item}\n"
        else:
            message += f"{value}\n"
        message += "\n"
    
    message += f"### ---- {agent_id} END ----\n\n"
    
    # 状态更新
    if old_status:
        message += f"**Status 更新**: {old_status} → {new_status}\n"
    else:
        message += f"**Status 更新**: → {new_status}\n"
    
    # 追加到文件
    with open(comm_file, 'a', encoding='utf-8') as f:
        f.write(message)
    
    # 更新文件头部的状态
    update_header_status(comm_file, new_status, agent_id, timestamp)
    
    log_success(f"已写入消息到 {comm_file.name}")


def update_header_status(comm_file: Path, status: str, agent: str, timestamp: str) -> None:
    """更新通信文件头部的状态信息"""
    content = comm_file.read_text(encoding='utf-8')
    
    # 更新状态
    content = re.sub(
        r'- \*\*Status\*\*:.*',
        f'- **Status**: `{status}`',
        content
    )
    
    # 更新最后更新
    content = re.sub(
        r'- \*\*最后更新\*\*:.*',
        f'- **最后更新**: {agent} @ {timestamp}',
        content
    )
    
    comm_file.write_text(content, encoding='utf-8')


def read_latest_message(task_dir: Path, filter_agent: Optional[str] = None) -> Dict[str, Any]:
    """读取最新的消息"""
    comm_file = get_comm_file(task_dir)
    
    if not comm_file.exists():
        log_error(f"通信文件不存在: {comm_file}")
        sys.exit(1)
    
    content = comm_file.read_text(encoding='utf-8')
    
    # 提取所有消息块
    pattern = (
        r'(?:^|\n)(?:#{1,6}\s*)?----\s*(Agent-\w+)\s+START\s+@\s+'
        r'([\d\-:\s]+?)\s+----\s*\n(.*?)\n(?:#{1,6}\s*)?----\s*\1\s+END\s*----'
    )
    matches = re.findall(pattern, content, re.DOTALL)
    
    if not matches:
        return {"error": "没有找到消息"}
    
    # 过滤特定 Agent
    if filter_agent:
        matches = [m for m in matches if m[0] == filter_agent]
        if not matches:
            return {"error": f"没有找到 {filter_agent} 的消息"}
    
    # 返回最新消息
    agent_id, timestamp, msg_content = matches[-1]
    
    return {
        "agent": agent_id,
        "timestamp": timestamp,
        "content": msg_content.strip(),
        "status": parse_status(content)
    }


def check_status(task_dir: Path) -> Dict[str, Any]:
    """检查当前状态"""
    comm_file = get_comm_file(task_dir)
    
    if not comm_file.exists():
        return {"error": "通信文件不存在"}
    
    content = comm_file.read_text(encoding='utf-8')
    
    status = parse_status(content)
    last_agent = parse_last_agent(content)
    
    # 提取轮次
    round_match = re.search(r'- \*\*当前轮次\*\*:\s*(\d+)', content)
    current_round = int(round_match.group(1)) if round_match else 0
    
    return {
        "status": status or "UNKNOWN",
        "last_agent": last_agent or "None",
        "current_round": current_round,
        "file": str(comm_file)
    }


def cmd_write(args):
    """写入消息命令"""
    trellis_root = get_trellis_root()
    task_dir = trellis_root / "tasks" / args.task
    
    if not task_dir.exists():
        log_error(f"任务不存在: {args.task}")
        sys.exit(1)
    
    # 解析内容
    content = {}
    if args.files:
        content["修改文件"] = args.files
    if args.description:
        content["说明"] = args.description
    if args.how_to_verify:
        content["如何验证"] = args.how_to_verify
    
    # 写入
    write_message(
        task_dir,
        args.agent,
        args.operation,
        content,
        args.status,
        args.old_status
    )


def cmd_read(args):
    """读取消息命令"""
    trellis_root = get_trellis_root()
    task_dir = trellis_root / "tasks" / args.task
    
    result = read_latest_message(task_dir, args.filter)
    
    if "error" in result:
        log_error(result["error"])
        sys.exit(1)
    
    log_info(f"Agent: {result['agent']}")
    log_info(f"时间: {result['timestamp']}")
    log_info(f"状态: {result['status']}")
    print("\n内容:")
    print(result['content'])


def cmd_status(args):
    """检查状态命令"""
    trellis_root = get_trellis_root()
    task_dir = trellis_root / "tasks" / args.task
    
    result = check_status(task_dir)
    
    if "error" in result:
        log_error(result["error"])
        sys.exit(1)
    
    log_info(f"状态: {result['status']}")
    log_info(f"最后更新: {result['last_agent']}")
    log_info(f"当前轮次: {result['current_round']}")
    log_info(f"通信文件: {result['file']}")


def main():
    parser = argparse.ArgumentParser(
        description="Trellis Agent 通信管理工具"
    )
    
    subparsers = parser.add_subparsers(dest='command', help='命令')
    
    # write 命令
    write_parser = subparsers.add_parser('write', help='写入消息')
    write_parser.add_argument('--task', required=True, help='任务名称')
    write_parser.add_argument('--agent', required=True, help='Agent ID (如 Agent-Dev)')
    write_parser.add_argument('--operation', required=True, help='操作描述')
    write_parser.add_argument('--files', nargs='+', help='修改的文件列表')
    write_parser.add_argument('--description', help='详细说明')
    write_parser.add_argument('--how-to-verify', help='如何验证')
    write_parser.add_argument('--status', required=True, help='新状态')
    write_parser.add_argument('--old-status', help='旧状态')
    
    # read 命令
    read_parser = subparsers.add_parser('read', help='读取消息')
    read_parser.add_argument('--task', required=True, help='任务名称')
    read_parser.add_argument('--filter', help='过滤特定 Agent')
    
    # status 命令
    status_parser = subparsers.add_parser('status', help='检查状态')
    status_parser.add_argument('--task', required=True, help='任务名称')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    if args.command == 'write':
        cmd_write(args)
    elif args.command == 'read':
        cmd_read(args)
    elif args.command == 'status':
        cmd_status(args)


if __name__ == "__main__":
    main()
