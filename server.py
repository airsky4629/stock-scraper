from web import create_app

app = create_app()


if __name__ == "__main__":
    # 默认监听所有网卡，方便在局域网内访问；如只本机使用可改为 127.0.0.1
    app.run(host="0.0.0.0", port=8000, debug=True)