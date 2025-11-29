import os
import subprocess
import sys
from typing import Tuple, List
from io import StringIO
import logging

# 项目根目录：.../stock-scraper
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRAPER_PATH = os.path.join(ROOT_DIR, "scraper.py")
CONFIG_PATH = os.path.join(ROOT_DIR, "config", "config.json")


class ScraperOutputCapture:
    """
    捕获爬虫脚本的标准输出和标准错误。
    """
    def __init__(self):
        self.stdout_lines = []
        self.stderr_lines = []
        self.stdout_buffer = StringIO()
        self.stderr_buffer = StringIO()

    def get_stdout(self) -> str:
        return self.stdout_buffer.getvalue()

    def get_stderr(self) -> str:
        return self.stderr_buffer.getvalue()

    def get_all_lines(self) -> List[str]:
        """返回所有输出行（包括 stdout 和 stderr）"""
        all_lines = []
        stdout = self.get_stdout()
        stderr = self.get_stderr()
        if stdout:
            all_lines.extend(stdout.splitlines())
        if stderr:
            all_lines.extend(stderr.splitlines())
        return all_lines


def run_scraper() -> Tuple[bool, List[str], str]:
    """
    执行爬虫脚本并捕获输出。
    :return: (是否成功, 输出行列表, 错误信息)
    """
    if not os.path.exists(SCRAPER_PATH):
        return False, [], f"爬虫脚本不存在: {SCRAPER_PATH}"

    if not os.path.exists(CONFIG_PATH):
        return False, [], f"配置文件不存在: {CONFIG_PATH}"

    try:
        # 使用 subprocess 执行爬虫脚本，捕获输出
        result = subprocess.run(
            [sys.executable, SCRAPER_PATH],
            cwd=ROOT_DIR,
            capture_output=True,
            text=True,
            timeout=300,  # 5 分钟超时
            encoding='utf-8',
            errors='replace'  # 处理编码错误
        )

        # 收集所有输出行
        output_lines = []
        if result.stdout:
            output_lines.extend(result.stdout.splitlines())
        if result.stderr:
            output_lines.extend(result.stderr.splitlines())

        # 如果返回码非 0，视为失败
        if result.returncode != 0:
            error_msg = f"爬虫执行失败，返回码: {result.returncode}"
            if result.stderr:
                error_msg += f"\n错误信息: {result.stderr}"
            return False, output_lines, error_msg

        return True, output_lines, ""

    except subprocess.TimeoutExpired:
        return False, [], "爬虫执行超时（超过 5 分钟）"
    except Exception as e:
        return False, [], f"执行爬虫时发生异常: {str(e)}"

