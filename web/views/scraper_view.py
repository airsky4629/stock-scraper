from flask import Blueprint, render_template, jsonify, request

from ..services.scraper_service import run_scraper


scraper_bp = Blueprint("scraper", __name__)


@scraper_bp.route("/", methods=["GET", "POST"])
def test():
    """
    爬虫测试页面：
    - GET: 显示测试页面
    - POST: 执行爬虫并返回日志
    """
    if request.method == "POST":
        # 执行爬虫
        success, output_lines, error_msg = run_scraper()
        
        return jsonify({
            "success": success,
            "output": output_lines,
            "error": error_msg
        })

    # GET 请求：显示测试页面
    return render_template("scraper_test.html")


def register_scraper_routes(app):
    """
    将 scraper Blueprint 挂载到应用上。
    - '/scraper' -> 爬虫测试页面（scraper.test）
    """
    app.register_blueprint(scraper_bp, url_prefix="/scraper")

