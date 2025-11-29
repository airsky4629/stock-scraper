import os
import subprocess
import sys
import json
from typing import Generator

# 项目根目录：.../stock-scraper
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRAPER_PATH = os.path.join(ROOT_DIR, "scraper.py")
CONFIG_PATH = os.path.join(ROOT_DIR, "config", "config.json")


def run_scraper_stream() -> Generator[str, None, None]:
    """
    执行爬虫脚本并流式返回输出。
    使用生成器实时产生日志行。
    :yield: 日志行（JSON 格式字符串）
    """
    if not os.path.exists(SCRAPER_PATH):
        error_data = json.dumps({"type": "error", "message": f"爬虫脚本不存在: {SCRAPER_PATH}"}, ensure_ascii=False)
        yield f'data: {error_data}\n\n'
        return

    if not os.path.exists(CONFIG_PATH):
        error_data = json.dumps({"type": "error", "message": f"配置文件不存在: {CONFIG_PATH}"}, ensure_ascii=False)
        yield f'data: {error_data}\n\n'
        return

    try:
        # 使用 Popen 实时读取输出
        process = subprocess.Popen(
            [sys.executable, SCRAPER_PATH],
            cwd=ROOT_DIR,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,  # 将 stderr 合并到 stdout
            text=True,
            bufsize=1,  # 行缓冲
            encoding='utf-8',
            errors='replace'
        )

        # 实时读取输出
        try:
            for line in iter(process.stdout.readline, ''):
                if line:
                    # 清理行尾换行符
                    line = line.rstrip('\n\r')
                    if line:
                        # 发送日志行（SSE 格式）
                        log_data = json.dumps({"type": "log", "line": line}, ensure_ascii=False)
                        yield f'data: {log_data}\n\n'
            
            # 等待进程结束
            process.wait()
            
            # 发送完成消息
            if process.returncode == 0:
                done_data = json.dumps({"type": "done", "success": True, "message": "爬虫执行完成"}, ensure_ascii=False)
                yield f'data: {done_data}\n\n'
            else:
                done_data = json.dumps({"type": "done", "success": False, "message": f"爬虫执行失败，返回码: {process.returncode}"}, ensure_ascii=False)
                yield f'data: {done_data}\n\n'
                
        except Exception as e:
            error_data = json.dumps({"type": "error", "message": f"读取输出时发生异常: {str(e)}"}, ensure_ascii=False)
            yield f'data: {error_data}\n\n'
            process.kill()
            process.wait()

    except subprocess.TimeoutExpired:
        error_data = json.dumps({"type": "error", "message": "爬虫执行超时（超过 5 分钟）"}, ensure_ascii=False)
        yield f'data: {error_data}\n\n'
    except Exception as e:
        error_data = json.dumps({"type": "error", "message": f"执行爬虫时发生异常: {str(e)}"}, ensure_ascii=False)
        yield f'data: {error_data}\n\n'

