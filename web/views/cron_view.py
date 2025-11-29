from flask import Blueprint, render_template, request

from ..services.cron_service import get_crontab_text, set_crontab_text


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
        new_text = request.form.get("cron_text", "")
        ok, err = set_crontab_text(new_text or "")
        if ok:
            message = "crontab 更新成功，新的定时任务已生效。"
            success = True
        else:
            message = f"crontab 更新失败：{err}"
            success = False

    cron_text = get_crontab_text()
    return render_template(
        "cron_editor.html",
        cron_text=cron_text,
        message=message,
        success=success,
    )


def register_cron_routes(app):
    """
    将 cron Blueprint 挂载到应用上。
    - '/cron' -> 定时任务配置页面（cron.index）
    """
    app.register_blueprint(cron_bp, url_prefix="/cron")


