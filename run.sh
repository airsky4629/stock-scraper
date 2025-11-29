#!/bin/bash

# 股票监控系统 - 本地运行脚本 (Linux/macOS)
# 使用方法: ./run.sh

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  股票监控系统 - 本地运行脚本${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 检查 Python 版本
echo -e "${YELLOW}[1/4] 检查 Python 环境...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}错误: 未找到 python3，请先安装 Python 3.10+${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}✓ Python 版本: ${PYTHON_VERSION}${NC}"

# 检查 Python 版本是否 >= 3.10
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 10 ]); then
    echo -e "${RED}错误: 需要 Python 3.10 或更高版本，当前版本: ${PYTHON_VERSION}${NC}"
    exit 1
fi

# 检查配置文件
echo -e "${YELLOW}[2/4] 检查配置文件...${NC}"
if [ ! -f "config/config.json" ]; then
    echo -e "${RED}错误: 配置文件不存在: config/config.json${NC}"
    echo -e "${YELLOW}提示: 请确保配置文件存在${NC}"
    exit 1
fi
echo -e "${GREEN}✓ 配置文件存在${NC}"

# 检查并安装依赖
echo -e "${YELLOW}[3/4] 检查依赖...${NC}"
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}创建虚拟环境...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✓ 虚拟环境创建成功${NC}"
fi

# 激活虚拟环境
source venv/bin/activate

# 检查 pip
if ! command -v pip &> /dev/null; then
    echo -e "${YELLOW}安装 pip...${NC}"
    python3 -m ensurepip --upgrade
fi

# 安装/更新依赖
echo -e "${YELLOW}安装依赖包...${NC}"
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo -e "${GREEN}✓ 依赖安装完成${NC}"

# 检查日志文件
echo -e "${YELLOW}[4/5] 检查日志文件...${NC}"
if [ ! -f "scraper.log" ]; then
    touch scraper.log
    echo -e "${GREEN}✓ 日志文件已创建${NC}"
else
    echo -e "${GREEN}✓ 日志文件存在${NC}"
fi

# 配置和启动 cron
echo -e "${YELLOW}[5/5] 配置定时任务 (cron)...${NC}"

# 获取项目绝对路径
PROJECT_DIR=$(cd "$(dirname "$0")" && pwd)
PYTHON_PATH=$(which python3)

# 检查 cron 是否安装
if ! command -v crontab &> /dev/null; then
    echo -e "${YELLOW}⚠ 未找到 crontab，跳过定时任务配置${NC}"
    echo -e "${YELLOW}  提示: 如需定时任务，请安装 cron (Linux) 或使用 launchd (macOS)${NC}"
    CRON_AVAILABLE=false
else
    CRON_AVAILABLE=true
    
    # 检查 docker_crontab 文件是否存在
    DOCKER_CRON_FILE="$PROJECT_DIR/config/docker_crontab"
    if [ ! -f "$DOCKER_CRON_FILE" ]; then
        echo -e "${RED}错误: 未找到 crontab 模板文件: $DOCKER_CRON_FILE${NC}"
        CRON_AVAILABLE=false
    else
        # 创建临时 crontab 文件
        TEMP_CRON=$(mktemp)
        
        # 读取 docker_crontab 文件，替换 Docker 路径为本地路径
        sed "s|/home/appuser/app|$PROJECT_DIR|g; s|/usr/bin/python3|$PYTHON_PATH|g" "$DOCKER_CRON_FILE" > "$TEMP_CRON"
        
        # 添加注释头
        {
            echo "# 股票监控系统 - 自动生成的 crontab 配置"
            echo "# 项目路径: $PROJECT_DIR"
            echo "# 生成时间: $(date)"
            echo ""
            cat "$TEMP_CRON"
        } > "${TEMP_CRON}.tmp"
        mv "${TEMP_CRON}.tmp" "$TEMP_CRON"
        
        # 检查是否已有相关 crontab 配置
        EXISTING_CRON=$(crontab -l 2>/dev/null | grep -c "stock-scraper\|scraper.py" || echo "0")
        
        if [ "$EXISTING_CRON" -gt 0 ]; then
            echo -e "${YELLOW}⚠ 检测到已存在的定时任务配置${NC}"
            # 检查是否已经安装了当前项目的定时任务
            CURRENT_CRON=$(crontab -l 2>/dev/null | grep -c "$PROJECT_DIR/scraper.py" || echo "0")
            if [ "$CURRENT_CRON" -gt 0 ]; then
                echo -e "${GREEN}✓ 当前项目的定时任务已存在，跳过安装${NC}"
            else
                # 非交互式：自动更新（移除旧的股票监控任务，添加新的）
                if [ -t 0 ]; then
                    # 交互式终端，询问用户
                    echo -e "${YELLOW}  是否要更新定时任务配置? (y/n，默认: y)${NC}"
                    read -t 5 -r response || response="y"
                    if [[ "$response" =~ ^[Yy]$ ]] || [ -z "$response" ]; then
                        (crontab -l 2>/dev/null | grep -v "scraper.py" | grep -v "stock-scraper" || true; cat "$TEMP_CRON") | crontab -
                        echo -e "${GREEN}✓ 定时任务配置已更新${NC}"
                    else
                        echo -e "${YELLOW}⚠ 跳过定时任务配置${NC}"
                    fi
                else
                    # 非交互式，自动更新
                    (crontab -l 2>/dev/null | grep -v "scraper.py" | grep -v "stock-scraper" || true; cat "$TEMP_CRON") | crontab -
                    echo -e "${GREEN}✓ 定时任务配置已更新${NC}"
                fi
            fi
        else
            # 直接安装新的 crontab
            (crontab -l 2>/dev/null || true; cat "$TEMP_CRON") | crontab -
            echo -e "${GREEN}✓ 定时任务配置已安装${NC}"
        fi
        
        # 清理临时文件
        rm -f "$TEMP_CRON"
        
        # 检查 cron 服务状态（Linux）
        if [[ "$OSTYPE" != "darwin"* ]]; then
            if systemctl is-active --quiet cron 2>/dev/null || systemctl is-active --quiet crond 2>/dev/null; then
                echo -e "${GREEN}✓ Cron 服务正在运行${NC}"
            else
                echo -e "${YELLOW}⚠ Cron 服务未运行，尝试启动...${NC}"
                if sudo systemctl start cron 2>/dev/null || sudo systemctl start crond 2>/dev/null; then
                    echo -e "${GREEN}✓ Cron 服务已启动${NC}"
                else
                    echo -e "${YELLOW}⚠ 无法自动启动 Cron 服务，请手动启动${NC}"
                fi
            fi
        else
            # macOS 使用 launchd，cron 会自动运行
            echo -e "${GREEN}✓ Cron 配置已安装（macOS 使用 launchd 管理）${NC}"
        fi
    fi
fi

# 显示启动信息
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  启动 Flask 服务器...${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${YELLOW}访问地址:${NC}"
echo -e "  本地: ${GREEN}http://localhost:8000${NC}"
# 尝试获取本机 IP 地址（Linux/macOS）
if command -v hostname &> /dev/null; then
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        IP=$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null || echo "localhost")
    else
        # Linux
        IP=$(hostname -I | awk '{print $1}' 2>/dev/null || echo "localhost")
    fi
    if [ "$IP" != "localhost" ] && [ -n "$IP" ]; then
        echo -e "  网络: ${GREEN}http://${IP}:8000${NC}"
    fi
fi
echo ""
if [ "$CRON_AVAILABLE" = true ]; then
    echo -e "${YELLOW}定时任务:${NC}"
    echo -e "  已配置，可通过 ${GREEN}crontab -l${NC} 查看"
    echo -e "  可通过 ${GREEN}crontab -e${NC} 编辑"
    echo ""
fi
echo -e "${YELLOW}按 Ctrl+C 停止服务器${NC}"
echo ""

# 启动服务器
python3 server.py

