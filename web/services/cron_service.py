import os
import subprocess
from typing import Tuple

# 项目根目录：.../stock-scraper
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CRON_FILE_PATH = os.path.join(ROOT_DIR, "docker_crontab")


def get_crontab_text() -> str:
    """
    获取当前用户的 crontab 配置文本。
    优先调用 `crontab -l`，失败时回退读取项目内的 docker_crontab 文件。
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
            return result.stdout
    except Exception:
        # 忽略异常，回退到本地文件
        pass

    # 回退：读取项目内的 docker_crontab 文件
    if os.path.exists(CRON_FILE_PATH):
        with open(CRON_FILE_PATH, "r", encoding="utf-8") as f:
            return f.read()

    # 如果都不存在，返回一个示例模板，方便用户编辑
    return (
        "# 示例：每天早上 8 点、12 点 30 分、晚上 22 点 30 分运行爬虫\n"
        "# 0 8 * * * cd /home/appuser/app && /usr/bin/python3 scraper.py >> scraper.log 2>&1\n"
        "# 30 12 * * * cd /home/appuser/app && /usr/bin/python3 scraper.py >> scraper.log 2>&1\n"
        "# 30 22 * * * cd /home/appuser/app && /usr/bin/python3 scraper.py >> scraper.log 2>&1\n"
    )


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

    # 写入项目内的 cron 文件，方便持久化到镜像
    try:
        with open(CRON_FILE_PATH, "w", encoding="utf-8") as f:
            f.write(content)
    except Exception as e:
        return False, f"写入 docker_crontab 文件失败: {e}"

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


