from flask import request, render_template, Blueprint

from ..services.config_service import load_config, save_config, get_config_path


# 首页 Blueprint
main_bp = Blueprint("main", __name__)


@main_bp.route("/", methods=["GET"])
def home():
    """
    应用首页：展示简单欢迎页和导航菜单。
    """
    return render_template("index.html")


# 配置编辑 Blueprint
config_bp = Blueprint("config", __name__)


@config_bp.route("/", methods=["GET", "POST"])
def index():
    """
    配置编辑首页：展示并保存 config.json。
    """
    message = ""
    success = True

    if request.method == "POST":
        raw = request.form.get("config_json", "")
        ok, err = save_config(raw)
        if ok:
            message = "保存成功，JSON 格式校验通过。"
            success = True
        else:
            message = f"保存失败：JSON 格式错误，请检查。\n错误信息：{err}"
            success = False

    config_text = load_config()
    return render_template(
        "config_editor.html",
        config_json=config_text,
        message=message,
        success=success,
        config_path=get_config_path(),
    )


def register_routes(app):
    """
    将 Blueprint 挂载到应用上。
    - '/'       -> 首页（main.home）
    - '/config' -> 配置编辑页（config.index）
    """
    app.register_blueprint(main_bp, url_prefix="/")
    app.register_blueprint(config_bp, url_prefix="/config")


