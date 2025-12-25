from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required
from app.auth import bp
from app.auth.forms import LoginForm
from app.models import User

@bp.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash("Пользователь деактивирован", "danger")
            else:
                login_user(user, remember=form.remember_me.data)
                next_page = request.args.get("next") or url_for("index")
                return redirect(next_page)
        else:
            flash("Неверный логин или пароль", "danger")
    return render_template("auth/login.html", form=form)

@bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))