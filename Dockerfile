# --- Stage 1: Build Environment ---
# 使用官方Ubuntu 22.04作为基础镜像
FROM ubuntu:22.04

# 设置环境变量，避免交互式提示
ENV TZ=Asia/Shanghai
ENV DEBIAN_FRONTEND=noninteractive
# Set system timezone to Beijing (Asia/Shanghai)
RUN ln -snf /usr/share/zoneinfo/Asia/Shanghai /etc/localtime && \
    echo "Asia/Shanghai" > /etc/timezone

# 更新apt包列表并安装Python3, pip, 必要的构建工具和cron
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    python3.10 \
    python3-pip \
    python3-venv \
    build-essential \
    tzdata \
    cron && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# 创建一个非root用户来运行应用，提高安全性
RUN useradd --create-home appuser
WORKDIR /home/appuser/app

# --- Stage 2: Application Setup ---
# 复制依赖文件并以appuser身份安装
COPY requirements.txt /home/appuser/app/
RUN chown appuser:appuser /home/appuser/app/requirements.txt
USER root
RUN pip3 install --no-cache-dir -r /home/appuser/app/requirements.txt

# 复制应用代码
COPY --chown=appuser:appuser . .

# 确保应用目录权限正确，并创建日志文件
RUN chown -R appuser:appuser /home/appuser/app && \
    touch /home/appuser/app/scraper.log && \
    chown appuser:appuser /home/appuser/app/scraper.log && \
    chmod 644 /home/appuser/app/scraper.log

# --- Stage 3: Cron & Entrypoint Setup ---
# 复制本地的crontab配置文件到镜像中（已迁移到 config 目录）
USER root
COPY ./config/docker_crontab /home/appuser/app/mycron
# 使用 root 用户为 appuser 安装 crontab
RUN crontab -u appuser /home/appuser/app/mycron

# 拷贝入口脚本并赋予可执行权限
COPY ./entrypoint.sh /home/appuser/app/entrypoint.sh
RUN chmod +x /home/appuser/app/entrypoint.sh

# 暴露 Flask 服务端口
EXPOSE 8000

# 设置容器启动时执行入口脚本（内部启动 cron + server.py）
# 注意：entrypoint.sh 必须以 root 用户运行（cron 需要 root 权限）
USER root
CMD ["/home/appuser/app/entrypoint.sh"]