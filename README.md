# 股票监控系统

一个基于 Flask 的股票监控系统，支持实时监控美股价格，当价格达到预设阈值时自动发送 DingTalk 通知。系统提供完整的 Web 管理界面，支持配置管理、定时任务管理、日志查看等功能。

## 功能特性

### 核心功能
- 📈 **股票价格监控**：实时监控美股价格，支持多个股票同时监控
- 🔔 **DingTalk 通知**：价格达到阈值时自动发送通知到钉钉群
- ⏰ **定时任务**：支持通过 crontab 配置定时执行监控任务
- 📝 **日志记录**：完整的执行日志记录和查看功能

### Web 管理界面
- 🏠 **首页**：系统概览和快速导航
- ⚙️ **配置管理**：可视化配置股票监控参数和 DingTalk 机器人
  - 支持表单模式和 JSON 模式两种编辑方式
  - 实时保存配置，无需重启服务
- 📅 **定时任务管理**：可视化编辑 crontab 定时任务
  - 支持文本模式和可视化模式
  - 实时应用定时任务配置
- 🧪 **爬虫测试**：手动触发爬虫执行，实时查看执行日志
- 📋 **日志查看**：实时查看执行日志
  - 支持流式跟踪日志更新
  - 支持刷新和下载日志文件

## 快速开始

### 前置要求
- Docker 和 Docker Compose（推荐）
- 或 Python 3.10+（本地运行）

### Docker 部署（推荐）

1. **构建 Docker 镜像**
   ```bash
   chmod +x build.sh
   ./build.sh
   ```

2. **运行容器**
   ```bash
   docker run -d \
     --name stock-scraper \
     -p 8000:8000 \
     stock-scaper:1.0.0
   ```

3. **访问 Web 界面**
   打开浏览器访问：`http://localhost:8000`

### 本地运行

#### 方式一：使用运行脚本（推荐）

**Linux/macOS:**
```bash
chmod +x run.sh
./run.sh
```

运行脚本会自动：
- 检查 Python 环境（需要 Python 3.10+）
- 检查配置文件
- 创建虚拟环境（如果不存在）
- 安装/更新依赖
- 创建日志文件（如果不存在）
- **自动配置定时任务（cron）**
- 启动 Flask 服务器

**注意**：
- Linux/macOS 系统需要安装 cron（通常已预装）
- 脚本会自动检测并配置定时任务
- 如果已存在定时任务配置，会提示是否更新

#### 方式二：手动运行

1. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

2. **配置定时任务（可选）**
   ```bash
   # 编辑 crontab，添加定时任务
   crontab -e
   
   # 或使用 docker_crontab 模板（运行脚本会自动处理路径替换）
   # 运行脚本会自动使用 config/docker_crontab 并替换路径
   ```
   
   定时任务示例（参考 `config/docker_crontab`）：
   ```
   0 8 * * * cd /path/to/stock-scraper && python3 scraper.py >> scraper.log 2>&1
   30 12 * * * cd /path/to/stock-scraper && python3 scraper.py >> scraper.log 2>&1
   30 22 * * * cd /path/to/stock-scraper && python3 scraper.py >> scraper.log 2>&1
   ```

3. **启动服务**
   ```bash
   python3 server.py
   ```

4. **访问 Web 界面**
   打开浏览器访问：`http://localhost:8000`

## 配置说明

### 配置文件位置
配置文件位于 `config/config.json`

### 配置结构

```json
{
  "api": {
    "endpoint": "API 端点地址",
    "default_params": {
      "resource_id": "资源ID",
      "group": "数据组",
      // ... 其他 API 参数
    }
  },
  "dingtalk_webhooks": [
    "钉钉机器人 Webhook URL 1",
    "钉钉机器人 Webhook URL 2"
  ],
  "stocks": [
    {
      "ticker": "股票代码（如 BABA）",
      "name": "股票名称（如 阿里巴巴）",
      "threshold": {
        "above": [160, 170, 180],  // 价格高于这些值时触发通知
        "below": [130, 140]        // 价格低于这些值时触发通知
      }
    }
  ]
}
```

### 配置说明

#### API 配置
- `endpoint`: 股票数据 API 的端点地址
- `default_params`: API 请求的默认参数

#### DingTalk 配置
- `dingtalk_webhooks`: 钉钉机器人的 Webhook URL 列表
  - 可以配置多个 Webhook，通知会发送到所有配置的群
  - 获取 Webhook URL：在钉钉群中添加自定义机器人，获取 Webhook 地址

#### 股票监控配置
- `ticker`: 股票代码（如 BABA、NIO、LI 等）
- `name`: 股票中文名称
- `threshold`: 价格阈值配置
  - `above`: 当价格高于列表中的任一值时触发通知
  - `below`: 当价格低于列表中的任一值时触发通知

### 通过 Web 界面配置

1. 访问 `http://localhost:8000/config`
2. 选择**表单模式**（默认）或 **JSON 模式**
3. 在表单模式下：
   - 添加/编辑股票：点击股票卡片展开编辑
   - 配置阈值：使用输入框添加阈值，点击 `-` 删除
   - 配置 DingTalk：添加或删除 Webhook URL
4. 点击**保存配置**按钮保存更改

## 使用方法

### Web 界面使用

#### 1. 配置管理页面
- **访问路径**：`http://localhost:8000/config`
- **功能**：
  - 添加/编辑/删除股票监控配置
  - 配置价格阈值（高于/低于）
  - 配置 DingTalk 机器人 Webhook
  - 支持表单模式和 JSON 模式切换
  - 实时保存，无需重启服务

#### 2. 定时任务管理页面
- **访问路径**：`http://localhost:8000/cron`
- **功能**：
  - 可视化编辑 crontab 定时任务
  - 支持文本模式和可视化模式
  - 实时应用定时任务配置
  - 显示配置来源信息

**定时任务示例**：
```
# 每 5 分钟执行一次
*/5 * * * * cd /home/appuser/app && python3 scraper.py >> scraper.log 2>&1

# 每天上午 9 点和下午 3 点执行
0 9,15 * * * cd /home/appuser/app && python3 scraper.py >> scraper.log 2>&1
```

#### 3. 爬虫测试页面
- **访问路径**：`http://localhost:8000/scraper`
- **功能**：
  - 手动触发爬虫执行
  - 实时查看执行日志（流式输出）
  - 查看执行状态和结果

#### 4. 日志查看页面
- **访问路径**：`http://localhost:8000/log`
- **功能**：
  - 实时跟踪日志更新（流式输出）
  - 暂停/继续跟踪
  - 刷新日志（显示最新 100 行）
  - 清空显示
  - 下载整个日志文件

### 命令行使用

#### 手动执行爬虫
```bash
python3 scraper.py
```

#### 查看日志
```bash
tail -f scraper.log
```

#### 编辑定时任务
```bash
crontab -e
```

## Docker 部署详解

### 构建镜像
```bash
./build.sh
```

### 运行容器
```bash
docker run -d \
  --name stock-scraper \
  -p 8000:8000 \
  --restart unless-stopped \
  stock-scaper:1.0.0
```

### 查看日志
```bash
# 查看容器日志
docker logs -f stock-scraper

# 查看应用日志
docker exec stock-scraper tail -f /home/appuser/app/scraper.log
```

### 进入容器
```bash
docker exec -it stock-scraper bash
```

### 停止和删除容器
```bash
# 停止容器
docker stop stock-scraper

# 删除容器
docker rm stock-scraper
```

## 项目结构

```
stock-scraper/
├── config/                 # 配置文件目录
│   ├── config.json        # 主配置文件（股票监控配置）
│   └── docker_crontab     # Docker 环境下的 crontab 配置
├── templates/             # HTML 模板文件
│   ├── index.html         # 首页
│   ├── config_editor.html # 配置管理页面
│   ├── cron_editor.html   # 定时任务管理页面
│   ├── scraper_test.html  # 爬虫测试页面
│   └── log_viewer.html    # 日志查看页面
├── run.sh                 # 本地运行脚本 (Linux/macOS)
├── web/                   # Web 应用代码
│   ├── __init__.py        # Flask 应用工厂
│   ├── services/          # 业务逻辑服务
│   │   ├── config_service.py  # 配置管理服务
│   │   ├── cron_service.py    # 定时任务服务
│   │   ├── log_service.py     # 日志服务
│   │   └── scraper_service.py # 爬虫服务
│   └── views/            # 视图控制器
│       ├── config_view.py # 配置管理视图
│       ├── cron_view.py   # 定时任务视图
│       ├── log_view.py    # 日志查看视图
│       └── scraper_view.py # 爬虫测试视图
├── scraper.py             # 核心爬虫脚本
├── server.py              # Flask 服务器入口
├── entrypoint.sh          # Docker 容器入口脚本
├── Dockerfile             # Docker 镜像构建文件
├── build.sh               # Docker 构建脚本
├── requirements.txt       # Python 依赖
└── README.md              # 项目说明文档
```

## 常见问题

### 1. 如何获取 DingTalk Webhook URL？
1. 在钉钉群中，点击右上角设置
2. 选择「智能群助手」→「添加机器人」
3. 选择「自定义」机器人
4. 设置机器人名称和头像
5. 选择「加签」或「自定义关键词」
6. 复制 Webhook 地址到配置中

### 2. 定时任务不执行怎么办？
- **Docker 环境**：
  - 检查 crontab 配置是否正确
  - 检查日志文件权限
  - 在 Web 界面查看定时任务配置
  - 查看容器日志：`docker logs stock-scraper`
- **本地环境**：
  - 检查 cron 服务是否运行：`systemctl status cron` (Linux) 或查看系统日志 (macOS)
  - 查看 crontab 配置：`crontab -l`
  - 检查 Python 路径是否正确：`which python3`
  - 检查项目路径是否正确
  - 查看日志文件：`tail -f scraper.log`

### 3. 如何修改监控频率？
- 访问 `http://localhost:8000/cron`
- 编辑定时任务的执行时间
- 保存后自动应用

### 4. 日志文件在哪里？
- Docker 环境：`/home/appuser/app/scraper.log`
- 本地环境：项目根目录下的 `scraper.log`
- 可通过 Web 界面下载日志文件

### 5. 如何添加新的股票监控？
- 访问 `http://localhost:8000/config`
- 点击「添加股票」按钮
- 填写股票代码、名称和阈值
- 保存配置

### 6. Web 界面无法访问？
- **Docker 环境**：
  - 检查容器是否运行：`docker ps`
  - 检查端口映射：确保 8000 端口已映射
  - 查看容器日志：`docker logs stock-scraper`
- **本地环境**：
  - 检查服务器是否运行：查看终端输出
  - 检查端口是否被占用：`lsof -i :8000` (macOS/Linux)
  - 检查防火墙设置
  - 尝试访问：`http://localhost:8000`

### 7. 本地运行脚本如何配置 cron？
- 运行脚本会自动检测并配置 cron
- 如果已存在定时任务，会提示是否更新
- 可以手动查看：`crontab -l`
- 可以手动编辑：`crontab -e`
- 在 Web 界面 (`http://localhost:8000/cron`) 也可以管理定时任务

## 技术栈

- **后端框架**：Flask
- **前端**：原生 JavaScript + HTML/CSS
- **数据源**：百度股市通 API
- **通知**：DingTalk Webhook
- **定时任务**：Linux Cron
- **容器化**：Docker

## 开发说明

### 本地开发
```bash
# 安装依赖
pip install -r requirements.txt

# 启动开发服务器
python3 server.py
```

### 代码结构
- **MVC 架构**：采用 Model-View-Controller 模式
- **Blueprint 路由**：使用 Flask Blueprint 组织路由
- **服务层**：业务逻辑封装在 services 目录
- **视图层**：路由处理在 views 目录

## 许可证

本项目仅供学习和研究使用。

## 更新日志

### v1.0.0
- ✅ 基础股票监控功能
- ✅ Web 管理界面
- ✅ 配置管理（表单模式 + JSON 模式）
- ✅ 定时任务管理（可视化编辑）
- ✅ 爬虫测试功能
- ✅ 日志查看和下载
- ✅ Docker 容器化支持
- ✅ 响应式设计（支持移动端）

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题或建议，请通过 Issue 反馈。

