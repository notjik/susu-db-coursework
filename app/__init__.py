from flask import Flask, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager, current_user
from config import Config

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message_category = "warning"

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # CLI: create-admin
    @app.cli.command("create-admin")
    def create_admin():
        """Создать администратора (username=admin, password=admin123 если нет)"""
        from app.models import User
        if User.query.filter_by(username="admin").first():
            print("Админ уже существует")
            return
        user = User(username="admin", email="admin@example.com", role="admin")
        user.set_password("admin123")
        db.session.add(user)
        db.session.commit()
        print("Создан admin / admin123")

    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix="/auth")

    from app.employee import bp as employee_bp
    app.register_blueprint(employee_bp, url_prefix="/employee")

    from app.hr import bp as hr_bp
    app.register_blueprint(hr_bp, url_prefix="/hr")

    from app.admin import bp as admin_bp
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.route("/")
    def index():
        if current_user.is_authenticated:
            if current_user.role == "admin":
                return redirect(url_for("admin.dashboard"))
            if current_user.role == "hr_specialist":
                return redirect(url_for("hr.dashboard"))
            return redirect(url_for("employee.dashboard"))
        return render_template("landing.html")

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    return app