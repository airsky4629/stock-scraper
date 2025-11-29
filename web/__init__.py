import os

from flask import Flask

from .views.config_view import register_routes
from .views.cron_view import register_cron_routes
from .views.scraper_view import register_scraper_routes
from .views.log_view import register_log_routes


def create_app() -> Flask:
    """
    应用工厂：创建并配置 Flask 应用。

    这里显式指定 templates 目录为项目根下的 `templates/`，
    避免因包名为 `web` 时，Flask 默认去 `web/templates/` 下寻找模板导致找不到。
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    template_dir = os.path.join(base_dir, "templates")

    app = Flask(__name__, template_folder=template_dir)

    # 注册首页与配置编辑路由
    register_routes(app)
    # 注册 crontab 配置路由
    register_cron_routes(app)
    # 注册爬虫测试路由
    register_scraper_routes(app)
    # 注册日志查看路由
    register_log_routes(app)

    return app


