from flask import render_template
from flask_login import login_required, current_user
from app.employee import bp
from app.utils import call_db_function
from app.models import RewardPenalty, Qualification, ServiceHistory

@bp.route("/profile")
@login_required
def profile():
    employee = current_user.employee
    rewards = []
    penalties = []
    quals = []
    history = []
    if employee:
        rewards = RewardPenalty.query.filter_by(employee_id=employee.employee_id, type="Поощрение").order_by(RewardPenalty.date.desc()).limit(5).all()
        penalties = RewardPenalty.query.filter_by(employee_id=employee.employee_id, type="Взыскание").order_by(RewardPenalty.date.desc()).limit(5).all()
        quals = Qualification.query.filter_by(employee_id=employee.employee_id).order_by(Qualification.completion_date.desc()).limit(5).all()
        history = ServiceHistory.query.filter_by(employee_id=employee.employee_id).order_by(ServiceHistory.start_date.desc()).limit(5).all()
    return render_template("employee/profile.html", employee=employee, rewards=rewards, penalties=penalties, quals=quals, history=history)

@bp.route("/dashboard")
@login_required
def dashboard():
    employee = current_user.employee
    service_history = []
    qualifications = []
    staffing_info = None
    manager = None
    if employee and employee.staffing:
        staffing_info = employee.staffing
        # Определяем руководителя отдела/подразделения
        if staffing_info.department and staffing_info.department.manager:
            manager = staffing_info.department.manager
        elif staffing_info.division and staffing_info.division.manager:
            manager = staffing_info.division.manager
        # Послужной список через функцию
        service_history = call_db_function(
            "SELECT * FROM get_employee_service_history(:emp_id)",
            emp_id=employee.employee_id,
        )
        qualifications = call_db_function(
            "SELECT * FROM get_employee_qualifications(:emp_id)",
            emp_id=employee.employee_id,
        )
    return render_template(
        "dashboards/employee_dashboard.html",
        employee=employee,
        staffing=staffing_info,
        manager=manager,
        service_history=service_history,
        qualifications=qualifications,
    )