#!/bin/bash

# 开启严格模式：一旦有命令出错（非 0），立即退出
set -e

# 1. 启动 cron 守护进程（前台模式 -f），
#    放到后台运行，这样当前脚本可以继续执行后面的命令
echo "[entrypoint] 启动 cron 守护进程..."
cron -f &
# 记录 cron 进程 PID，方便后续优雅退出
CRON_PID=$!

# 2. 以 appuser 身份启动 Flask 配置服务（server.py）
#    - 使用 su - appuser 切换到非 root 账户
#    - 确保在 /home/appuser/app 目录下执行
echo "[entrypoint] 启动 Flask 配置服务 (server.py)..."
su - appuser -c "cd /home/appuser/app && python3 server.py"

# 3. 如果走到这里，说明 Flask 进程已经退出
#    此时我们也一并把 cron 停掉，然后再退出容器
echo "[entrypoint] Flask 进程退出，准备关闭 cron..."
kill "${CRON_PID}" >/dev/null 2>&1 || true
wait "${CRON_PID}" 2>/dev/null || true

echo "[entrypoint] 退出。"


