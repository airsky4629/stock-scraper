import json
import os
from typing import Tuple

# 项目根目录：.../stock-scraper
# __file__ 位于 web/services/config_service.py，因此需要向上三级目录
# web/services/config_service.py -> web/services -> web -> stock-scraper
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONFIG_PATH = os.path.join(ROOT_DIR, "config", "config.json")


def get_config_path() -> str:
    """返回配置文件的绝对路径。"""
    return CONFIG_PATH


def load_config() -> str:
    """
    读取配置文件内容（格式化后返回字符串）。
    如果 JSON 已损坏，则原样返回文本，避免强行覆盖。
    """
    if not os.path.exists(CONFIG_PATH):
        return "{}"
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        raw = f.read()
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return raw
    return json.dumps(data, ensure_ascii=False, indent=2)


def save_config(raw_text: str) -> Tuple[bool, str]:
    """
    将文本保存为 JSON 配置文件。
    :return: (是否成功, 错误信息或空字符串)
    """
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as e:
        return False, str(e)

    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return True, ""


