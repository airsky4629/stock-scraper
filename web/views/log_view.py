from flask import Blueprint, render_template, Response, request

from ..services.log_service import tail_log_stream, get_log_path


log_bp = Blueprint("log", __name__)


@log_bp.route("/", methods=["GET"])
def viewer():
    """
    日志查看页面：显示日志查看界面
    """
    return render_template("log_viewer.html", log_path=get_log_path())


@log_bp.route("/stream", methods=["GET"])
def stream():
    """
    流式返回日志内容（Server-Sent Events）
    支持查询参数：
    - follow: true/false，是否持续跟踪文件（默认 true）
    - lines: 初始读取的行数（默认 100）
    """
    follow = request.args.get("follow", "true").lower() == "true"
    try:
        lines = int(request.args.get("lines", "100"))
    except (ValueError, TypeError):
        lines = 100
    
    def generate():
        for chunk in tail_log_stream(follow=follow, lines=lines):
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


def register_log_routes(app):
    """
    将 log Blueprint 挂载到应用上。
    - '/log' -> 日志查看页面（log.viewer）
    - '/log/stream' -> 流式日志输出
    """
    app.register_blueprint(log_bp, url_prefix="/log")

