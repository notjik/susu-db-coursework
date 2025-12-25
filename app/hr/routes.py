from datetime import date
from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required
from sqlalchemy.orm import joinedload
from app.hr import bp
from app.utils import role_required, call_db_function
from app.models import Department, Employee, StaffingTable
from app.hr.forms import EmployeeCreateForm, EmployeeEditForm
from app import db

@bp.route("/dashboard")
@login_required
@role_required("hr", "admin")
def dashboard():
    departments = Department.query.order_by(Department.name).all()
    dept_id = request.args.get("department_id", type=int) or (departments[0].department_id if departments else None)
    target_date = request.args.get("date", default=date.today().isoformat())
    staffing = []
    employees = []
    if dept_id:
        staffing = call_db_function(
            "SELECT * FROM get_staffing_with_vacancies(:dept_id, :target_date)",
            dept_id=dept_id,
            target_date=target_date,
        )
        employees = call_db_function(
            "SELECT * FROM get_department_employees(:dept_id)",
            dept_id=dept_id,
        )
    total_staffing = StaffingTable.query.count()
    total_employees = Employee.query.count()
    return render_template(
        "dashboards/hr_dashboard.html",
        departments=departments,
        dept_id=dept_id,
        target_date=target_date,
        staffing=staffing,
        employees=employees,
        total_staffing=total_staffing,
        total_employees=total_employees,
    )

@bp.route("/employees/new", methods=["GET", "POST"])
@login_required
@role_required("hr", "admin")
def create_employee():
    form = EmployeeCreateForm()
    staffing_choices = [
        (s.staffing_id, f"{s.position.name} — {s.department.name if s.department else s.division.name if s.division else 'N/A'} (утв. {s.approval_date})")
        for s in StaffingTable.query.order_by(StaffingTable.approval_date.desc()).all()
    ]
    form.staffing_id.choices = staffing_choices
    if form.validate_on_submit():
        employee = Employee(
            last_name=form.last_name.data.strip(),
            first_name=form.first_name.data.strip(),
            middle_name=form.middle_name.data.strip() if form.middle_name.data else None,
            birth_year=form.birth_year.data,
            staffing_id=form.staffing_id.data,
            hire_date=form.hire_date.data,
        )
        try:
            db.session.add(employee)
            db.session.commit()
            flash("Сотрудник создан", "success")
            return redirect(url_for("hr.dashboard"))
        except Exception as e:
            db.session.rollback()
            flash(f"Ошибка при создании: {e}", "danger")
    return render_template("hr/employees_new.html", form=form)

@bp.route("/employees", methods=["GET"])
@login_required
@role_required("hr", "admin")
def employees_list():
    employees = (
        Employee.query
        .options(
            joinedload(Employee.staffing).joinedload(StaffingTable.position),
            joinedload(Employee.staffing).joinedload(StaffingTable.department),
            joinedload(Employee.staffing).joinedload(StaffingTable.division),
            joinedload(Employee.user),
        )
        .order_by(Employee.last_name, Employee.first_name)
        .all()
    )
    return render_template("hr/employees_list.html", employees=employees)

@bp.route("/employees/<int:emp_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("hr", "admin")
def edit_employee(emp_id):
    emp = Employee.query.get_or_404(emp_id)
    form = EmployeeEditForm(obj=emp)

    staffing_choices = [
        (s.staffing_id, f"{s.position.name} — {s.department.name if s.department else s.division.name if s.division else 'N/A'} (утв. {s.approval_date})")
        for s in StaffingTable.query.order_by(StaffingTable.approval_date.desc()).all()
    ]
    form.staffing_id.choices = staffing_choices

    if form.validate_on_submit():
        emp.last_name = form.last_name.data.strip()
        emp.first_name = form.first_name.data.strip()
        emp.middle_name = form.middle_name.data.strip() or None
        emp.birth_year = form.birth_year.data
        emp.hire_date = form.hire_date.data
        emp.staffing_id = form.staffing_id.data
        db.session.commit()
        flash("Данные сотрудника обновлены", "success")
        return redirect(url_for("hr.employees_list"))

    return render_template("hr/employee_edit.html", form=form, employee=emp)