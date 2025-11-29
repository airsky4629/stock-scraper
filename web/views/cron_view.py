from flask import Blueprint, render_template, request, jsonify

from ..services.cron_service import (
    get_crontab_text,
    set_crontab_text,
    parse_crontab,
    build_crontab,
)


cron_bp = Blueprint("cron", __name__)


@cron_bp.route("/", methods=["GET", "POST"])
def index():
    """
    定时任务配置页面：
    - 读取/展示当前 crontab 配置；
    - 修改后实时更新容器内 appuser 用户的 crontab。
    """
    message = ""
    success = True

    if request.method == "POST":
        # 支持两种提交方式：原始文本或可视化编辑后的任务列表
        if request.is_json:
            # JSON 请求：可视化编辑模式
            data = request.get_json()
            tasks = data.get("tasks", [])
            if tasks:
                cron_text = build_crontab(tasks)
            else:
                cron_text = ""
        else:
            # 表单请求：原始文本模式
            cron_text = request.form.get("cron_text", "")

        ok, err = set_crontab_text(cron_text or "")
        if ok:
            message = "crontab 更新成功，新的定时任务已生效。"
            success = True
        else:
            message = f"crontab 更新失败：{err}"
            success = False

        # 如果是 JSON 请求，返回 JSON 响应
        if request.is_json:
            if ok:
                cron_text, source = get_crontab_text()
                tasks = parse_crontab(cron_text)
                return jsonify({
                    "success": True,
                    "message": message,
                    "tasks": tasks,
                    "source": source
                })
            else:
                return jsonify({
                    "success": False,
                    "message": message
                }), 400

    cron_text, source = get_crontab_text()
    tasks = parse_crontab(cron_text)
    return render_template(
        "cron_editor.html",
        cron_text=cron_text,
        tasks=tasks,
        source=source,
        message=message,
        success=success,
    )


def register_cron_routes(app):
    """
    将 cron Blueprint 挂载到应用上。
    - '/cron' -> 定时任务配置页面（cron.index）
    """
    app.register_blueprint(cron_bp, url_prefix="/cron")


