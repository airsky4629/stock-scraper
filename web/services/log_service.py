import os
import time
import json
from typing import Generator

# 项目根目录：.../stock-scraper
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOG_PATH = os.path.join(ROOT_DIR, "scraper.log")


def tail_log_stream(follow: bool = True, lines: int = 100) -> Generator[str, None, None]:
    """
    流式读取日志文件内容。
    类似于 tail -f 命令的行为。
    :param follow: 是否持续跟踪文件（类似 tail -f）
    :param lines: 初始读取的行数（从文件末尾开始）
    :yield: 日志行（SSE 格式字符串）
    """
    if not os.path.exists(LOG_PATH):
        error_data = json.dumps({"type": "error", "message": f"日志文件不存在: {LOG_PATH}"}, ensure_ascii=False)
        yield f'data: {error_data}\n\n'
        return

    try:
        # 首先读取文件的最后 N 行
        with open(LOG_PATH, 'r', encoding='utf-8', errors='replace') as f:
            # 读取所有行
            all_lines = f.readlines()
            # 只发送最后 N 行
            start_idx = max(0, len(all_lines) - lines)
            for line in all_lines[start_idx:]:
                line = line.rstrip('\n\r')
                if line:
                    log_data = json.dumps({"type": "log", "line": line}, ensure_ascii=False)
                    yield f'data: {log_data}\n\n'

        # 如果 follow=True，持续跟踪文件变化
        if follow:
            # 记录当前文件大小（在读取完初始行之后）
            last_size = os.path.getsize(LOG_PATH)
            
            while True:
                try:
                    current_size = os.path.getsize(LOG_PATH)
                    
                    # 只有当文件大小真正增加时，才读取新增内容
                    if current_size > last_size:
                        with open(LOG_PATH, 'r', encoding='utf-8', errors='replace') as f:
                            # 移动到上次读取的位置
                            f.seek(last_size)
                            # 读取新增内容
                            new_content = f.read()
                            if new_content:
                                # 按行分割并发送
                                for line in new_content.splitlines():
                                    line = line.rstrip('\n\r')
                                    if line:
                                        log_data = json.dumps({"type": "log", "line": line}, ensure_ascii=False)
                                        yield f'data: {log_data}\n\n'
                        
                        last_size = current_size
                    elif current_size < last_size:
                        # 文件被截断或重新创建，重新读取最后 N 行
                        with open(LOG_PATH, 'r', encoding='utf-8', errors='replace') as f:
                            all_lines = f.readlines()
                            start_idx = max(0, len(all_lines) - lines)
                            for line in all_lines[start_idx:]:
                                line = line.rstrip('\n\r')
                                if line:
                                    log_data = json.dumps({"type": "log", "line": line}, ensure_ascii=False)
                                    yield f'data: {log_data}\n\n'
                        last_size = current_size
                    # 如果文件大小没有变化，不发送任何数据，只休眠
                    
                    # 短暂休眠，避免 CPU 占用过高
                    time.sleep(0.5)
                    
                except (OSError, IOError) as e:
                    # 文件可能被删除或无法访问
                    error_data = json.dumps({"type": "error", "message": f"读取日志文件时发生错误: {str(e)}"}, ensure_ascii=False)
                    yield f'data: {error_data}\n\n'
                    time.sleep(1)
                except Exception as e:
                    error_data = json.dumps({"type": "error", "message": f"跟踪日志文件时发生异常: {str(e)}"}, ensure_ascii=False)
                    yield f'data: {error_data}\n\n'
                    break
        else:
            # 不跟踪，只发送完成消息
            done_data = json.dumps({"type": "done", "message": "日志读取完成"}, ensure_ascii=False)
            yield f'data: {done_data}\n\n'
            
    except Exception as e:
        error_data = json.dumps({"type": "error", "message": f"打开日志文件时发生异常: {str(e)}"}, ensure_ascii=False)
        yield f'data: {error_data}\n\n'


def get_log_path() -> str:
    """返回日志文件的绝对路径。"""
    return LOG_PATH


def get_recent_logs(lines: int = 100) -> list:
    """
    获取日志文件的最后 N 行（不跟踪）。
    用于刷新功能，返回纯数据列表，不进行流式传输。
    :param lines: 要读取的行数（从文件末尾开始）
    :return: 日志行列表
    """
    if not os.path.exists(LOG_PATH):
        return []
    
    try:
        with open(LOG_PATH, 'r', encoding='utf-8', errors='replace') as f:
            all_lines = f.readlines()
            # 只返回最后 N 行
            start_idx = max(0, len(all_lines) - lines)
            result = []
            for line in all_lines[start_idx:]:
                line = line.rstrip('\n\r')
                if line:
                    result.append(line)
            return result
    except Exception as e:
        # 返回错误信息作为日志行
        return [f"读取日志文件时发生错误: {str(e)}"]

