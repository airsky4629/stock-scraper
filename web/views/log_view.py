from flask import Blueprint, render_template, Response, request, jsonify, send_file
import os

from ..services.log_service import tail_log_stream, get_log_path, get_recent_logs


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


@log_bp.route("/refresh", methods=["GET"])
def refresh():
    """
    刷新日志内容（非流式，返回JSON）
    支持查询参数：
    - lines: 要读取的行数（默认 100）
    """
    try:
        lines = int(request.args.get("lines", "100"))
    except (ValueError, TypeError):
        lines = 100
    
    logs = get_recent_logs(lines=lines)
    return jsonify({
        "success": True,
        "logs": logs,
        "count": len(logs)
    })


@log_bp.route("/download", methods=["GET"])
def download():
    """
    下载整个日志文件
    """
    log_path = get_log_path()
    
    if not os.path.exists(log_path):
        return jsonify({
            "success": False,
            "error": "日志文件不存在"
        }), 404
    
    try:
        # 生成下载文件名（包含时间戳）
        from datetime import datetime
        filename = f"scraper_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
        # 兼容 Flask 2.0+ (download_name) 和旧版本 (attachment_filename)
        try:
            return send_file(
                log_path,
                as_attachment=True,
                download_name=filename,
                mimetype='text/plain'
            )
        except TypeError:
            # Flask < 2.0 使用 attachment_filename
            return send_file(
                log_path,
                as_attachment=True,
                attachment_filename=filename,
                mimetype='text/plain'
            )
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"下载失败: {str(e)}"
        }), 500


def register_log_routes(app):
    """
    将 log Blueprint 挂载到应用上。
    - '/log' -> 日志查看页面（log.viewer）
    - '/log/stream' -> 流式日志输出（跟踪模式）
    - '/log/refresh' -> 刷新日志内容（非流式，返回JSON）
    - '/log/download' -> 下载整个日志文件
    """
    app.register_blueprint(log_bp, url_prefix="/log")

