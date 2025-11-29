import os
import re
import subprocess
import getpass
from typing import Tuple, List, Dict, Optional

# 项目根目录：.../stock-scraper
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CRON_FILE_PATH = os.path.join(ROOT_DIR, "config", "docker_crontab")


def get_crontab_text() -> Tuple[str, str]:
    """
    获取当前用户的 crontab 配置文本和来源信息。
    优先调用 `crontab -l`，失败时回退读取项目内的 docker_crontab 文件。
    :return: (配置文本, 来源描述)
    """
    # 优先尝试系统 crontab
    try:
        result = subprocess.run(
            ["crontab", "-l"],
            capture_output=True,
            text=True,
            check=False,
        )
        # 当用户没有 crontab 时，crontab -l 会返回非 0，并输出提示，视为无配置
        if result.returncode == 0 and result.stdout.strip():
            # 获取当前用户名
            try:
                username = getpass.getuser()
            except:
                username = "当前用户"
            return result.stdout, f"系统 crontab (用户: {username}, 命令: crontab -l)"
    except Exception as e:
        # 忽略异常，回退到本地文件
        pass

    # 回退：读取项目内的 config/docker_crontab 文件
    if os.path.exists(CRON_FILE_PATH):
        with open(CRON_FILE_PATH, "r", encoding="utf-8") as f:
            content = f.read()
            return content, f"配置文件 ({CRON_FILE_PATH})"

    # 如果都不存在，返回一个示例模板，方便用户编辑
    template = (
        "# 示例：每天早上 8 点、12 点 30 分、晚上 22 点 30 分运行爬虫\n"
        "# 0 8 * * * cd /home/appuser/app && /usr/bin/python3 /home/appuser/app/scraper.py >> /home/appuser/app/scraper.log 2>&1\n"
        "# 30 12 * * * cd /home/appuser/app && /usr/bin/python3 /home/appuser/app/scraper.py >> /home/appuser/app/scraper.log 2>&1\n"
        "# 30 22 * * * cd /home/appuser/app && /usr/bin/python3 /home/appuser/app/scraper.py >> /home/appuser/app/scraper.log 2>&1\n"
    )
    return template, "默认模板（系统 crontab 和配置文件均不存在）"


def set_crontab_text(text: str) -> Tuple[bool, str]:
    """
    设置当前用户的 crontab 配置。
    - 同时更新项目内的 docker_crontab 文件；
    - 使用 `crontab <file>` 命令让变更立即生效。
    :return: (是否成功, 错误信息或空字符串)
    """
    content = text.rstrip() + "\n"
    if not content.strip():
        return False, "crontab 内容不能为空。"

    # 写入项目内的 config/docker_crontab 文件，方便持久化到镜像
    try:
        # 确保 config 目录存在
        os.makedirs(os.path.dirname(CRON_FILE_PATH), exist_ok=True)
        with open(CRON_FILE_PATH, "w", encoding="utf-8") as f:
            f.write(content)
    except Exception as e:
        return False, f"写入 config/docker_crontab 文件失败: {e}"

    # 调用系统 crontab 命令，更新当前用户的定时任务
    try:
        result = subprocess.run(
            ["crontab", CRON_FILE_PATH],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            return False, f"执行 crontab 命令失败: {result.stderr or result.stdout}"
    except Exception as e:
        return False, f"调用 crontab 命令异常: {e}"

    return True, ""


def parse_cron_line(line: str) -> Optional[Dict]:
    """
    解析单行 crontab 配置，提取时间表达式和命令部分。
    格式：分 时 日 月 周 命令
    返回：{ "minute": "...", "hour": "...", "day": "...", "month": "...", "weekday": "...", "command": "..." }
    如果无法解析（如注释行），返回 None。
    """
    line = line.strip()
    if not line or line.startswith("#"):
        return None

    # 匹配标准的 cron 表达式：5 个时间字段 + 命令
    # 时间字段可以是数字、*、范围、列表等
    pattern = r"^(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(.+)$"
    match = re.match(pattern, line)
    if not match:
        return None

    return {
        "minute": match.group(1),
        "hour": match.group(2),
        "day": match.group(3),
        "month": match.group(4),
        "weekday": match.group(5),
        "command": match.group(6),
    }


def parse_crontab(cron_text: str) -> List[Dict]:
    """
    解析完整的 crontab 文本，返回任务列表。
    每个任务包含：时间字段（minute, hour, day, month, weekday）和命令（command）。
    注释行和空行会被跳过。
    """
    tasks = []
    for line in cron_text.split("\n"):
        parsed = parse_cron_line(line)
        if parsed:
            tasks.append(parsed)
    return tasks


def build_cron_line(task: Dict) -> str:
    """
    根据任务字典构建 crontab 行。
    task 必须包含：minute, hour, day, month, weekday, command
    """
    return f"{task['minute']} {task['hour']} {task['day']} {task['month']} {task['weekday']} {task['command']}"


def build_crontab(tasks: List[Dict]) -> str:
    """
    根据任务列表构建完整的 crontab 文本。
    """
    lines = [build_cron_line(task) for task in tasks]
    return "\n".join(lines) + "\n" if lines else ""


