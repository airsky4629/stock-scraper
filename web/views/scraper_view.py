from flask import Blueprint, render_template, Response, request

from ..services.scraper_service import run_scraper_stream


scraper_bp = Blueprint("scraper", __name__)


@scraper_bp.route("/", methods=["GET"])
def test():
    """
    爬虫测试页面：显示测试界面
    """
    return render_template("scraper_test.html")


@scraper_bp.route("/run", methods=["GET", "POST"])
def run():
    """
    执行爬虫并流式返回日志（Server-Sent Events）
    支持 GET 和 POST 请求
    """
    def generate():
        for chunk in run_scraper_stream():
            yield chunk
    
    return Response(
        generate(),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no',  # 禁用 nginx 缓冲
            'Connection': 'keep-alive'
        }
    )


def register_scraper_routes(app):
    """
    将 scraper Blueprint 挂载到应用上。
    - '/scraper' -> 爬虫测试页面（scraper.test）
    """
    app.register_blueprint(scraper_bp, url_prefix="/scraper")

