#!/bin/bash

# 开启严格模式：一旦有命令出错（非 0），立即退出
set -e

# 确保以 root 用户运行（cron 需要 root 权限）
if [ "$(id -u)" != "0" ]; then
    echo "[entrypoint] 错误：entrypoint.sh 必须以 root 用户运行"
    exit 1
fi

# 确保 /var/run 目录存在且有正确权限（cron 需要在这里创建 PID 文件）
mkdir -p /var/run
chmod 755 /var/run

# 确保日志文件存在且有正确权限（appuser 需要写入权限）
touch /home/appuser/app/scraper.log
chown appuser:appuser /home/appuser/app/scraper.log
chmod 644 /home/appuser/app/scraper.log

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


