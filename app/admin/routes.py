from flask import render_template, redirect, url_for, flash
from flask_login import login_required
from app.admin import bp
from app.utils import role_required
from app.models import Department, Division, Position, Employee, StaffingTable, User
from app.admin.forms import HRUserCreateForm, HRUserUpdateForm
from app import db
from sqlalchemy.orm import joinedload

@bp.route("/dashboard")
@login_required
@role_required("admin")
def dashboard():
    counts = {
        "departments": Department.query.count(),
        "divisions": Division.query.count(),
        "positions": Position.query.count(),
        "staffing": StaffingTable.query.count(),
        "employees": Employee.query.count(),
        "users": User.query.count(),
    }
    return render_template("dashboards/admin_dashboard.html", counts=counts)

@bp.route("/hr-users")
@login_required
@role_required("admin")
def hr_users_list():
    hr_users = (
        User.query.filter_by(role="hr")
        .options(joinedload(User.employee))
        .order_by(User.username)
        .all()
    )
    return render_template("admin/hr_user_list.html", hr_users=hr_users)

@bp.route("/hr-users/new", methods=["GET", "POST"])
@login_required
@role_required("admin")
def create_hr_user():
    form = HRUserCreateForm()

    employees = (
        Employee.query
        .outerjoin(User, User.employee_id == Employee.employee_id)
        .filter(User.id == None)
        .order_by(Employee.last_name, Employee.first_name)
        .all()
    )
    form.employee_id.choices = [(0, "— без привязки —")] + [
        (e.employee_id, f"{e.last_name} {e.first_name} ({e.employee_id})") for e in employees
    ]

    if form.validate_on_submit():
        user = User(
            username=form.username.data.strip(),
            email=form.email.data.strip(),
            role="hr",
        )
        user.set_password(form.password.data)
        if form.employee_id.data and form.employee_id.data != 0:
            user.employee_id = form.employee_id.data
        db.session.add(user)
        db.session.commit()
        flash("HR-пользователь создан", "success")
        return redirect(url_for("admin.hr_users_list"))

    return render_template("admin/hr_user_new.html", form=form)

@bp.route("/hr-users/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("admin")
def edit_hr_user(user_id):
    user = User.query.filter_by(id=user_id, role="hr").first_or_404()
    form = HRUserUpdateForm(obj=user)

    employees = (
        Employee.query
        .outerjoin(User, User.employee_id == Employee.employee_id)
        .filter((User.id == None) | (User.id == user.id))
        .order_by(Employee.last_name, Employee.first_name)
        .all()
    )
    form.employee_id.choices = [(0, "— без привязки —")] + [
        (e.employee_id, f"{e.last_name} {e.first_name} ({e.employee_id})") for e in employees
    ]

    if form.validate_on_submit():
        user.username = form.username.data.strip()
        user.email = form.email.data.strip()
        if form.employee_id.data and form.employee_id.data != 0:
            user.employee_id = form.employee_id.data
        else:
            user.employee_id = None
        if form.password.data:
            user.set_password(form.password.data)
        db.session.commit()
        flash("HR-пользователь обновлён", "success")
        return redirect(url_for("admin.hr_users_list"))

    return render_template("admin/hr_user_edit.html", form=form, user=user)