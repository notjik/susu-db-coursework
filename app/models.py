from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255))
    role = db.Column(db.String(20), nullable=False)  # employee, hr, admin
    employee_id = db.Column(db.Integer, db.ForeignKey("employees.employee_id"))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    employee = db.relationship("Employee", backref=db.backref("user", uselist=False), uselist=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class Department(db.Model):
    __tablename__ = "departments"

    department_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    manager_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "employees.employee_id",
            name="fk_departments_manager",
            use_alter=True,
            deferrable=True,
            initially="DEFERRED",
        ),
    )
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    manager = db.relationship(
        "Employee",
        foreign_keys=[manager_id],
        backref="managed_department",
        uselist=False,
    )
    divisions = db.relationship("Division", backref="department", lazy="dynamic")
    staffing_items = db.relationship("StaffingTable", backref="department", lazy="dynamic")


class Division(db.Model):
    __tablename__ = "divisions"

    division_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    department_id = db.Column(
        db.Integer, db.ForeignKey("departments.department_id"), nullable=False
    )
    manager_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "employees.employee_id",
            name="fk_divisions_manager",
            use_alter=True,
            deferrable=True,
            initially="DEFERRED",
        ),
    )
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    manager = db.relationship(
        "Employee",
        foreign_keys=[manager_id],
        backref="managed_division",
        uselist=False,
    )
    staffing_items = db.relationship("StaffingTable", backref="division", lazy="dynamic")


class Position(db.Model):
    __tablename__ = "positions"

    position_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    salary = db.Column(db.Numeric(10, 2), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    staffing_items = db.relationship("StaffingTable", backref="position", lazy="dynamic")


class StaffingTable(db.Model):
    __tablename__ = "staffing_table"

    staffing_id = db.Column(db.Integer, primary_key=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.department_id"))
    division_id = db.Column(db.Integer, db.ForeignKey("divisions.division_id"))
    position_id = db.Column(db.Integer, db.ForeignKey("positions.position_id"), nullable=False)
    unit_count = db.Column(db.Integer, nullable=False)
    approval_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    employees = db.relationship("Employee", backref="staffing", lazy="dynamic")

    @property
    def org_unit(self):
        return self.department or self.division


class Employee(db.Model):
    __tablename__ = "employees"

    employee_id = db.Column(db.Integer, primary_key=True)
    last_name = db.Column(db.String(50), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    middle_name = db.Column(db.String(50))
    birth_year = db.Column(db.Integer, nullable=False)
    staffing_id = db.Column(db.Integer, db.ForeignKey("staffing_table.staffing_id"), nullable=False)
    hire_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    service_history = db.relationship("ServiceHistory", backref="employee", lazy="dynamic")
    rewards_penalties = db.relationship("RewardPenalty", backref="employee", lazy="dynamic")
    qualifications = db.relationship("Qualification", backref="employee", lazy="dynamic")

    @property
    def full_name(self):
        return " ".join(filter(None, [self.last_name, self.first_name, self.middle_name]))

    @property
    def current_position(self):
        return self.staffing.position if self.staffing else None

    @property
    def current_org_unit(self):
        return self.staffing.department or self.staffing.division if self.staffing else None


class ServiceHistory(db.Model):
    __tablename__ = "service_history"

    history_id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey("employees.employee_id"), nullable=False)
    position_id = db.Column(db.Integer, db.ForeignKey("positions.position_id"), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date)
    reason = db.Column(
        db.Enum(
            "Прием на работу",
            "Перевод",
            "Повышение",
            "Понижение",
            "Увольнение",
            name="service_reason",
        ),
        nullable=False,
    )
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class RewardPenalty(db.Model):
    __tablename__ = "rewards_penalties"

    reward_penalty_id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey("employees.employee_id"), nullable=False)
    type = db.Column(db.Enum("Поощрение", "Взыскание", name="reward_penalty_type"), nullable=False)
    date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text, nullable=False)
    basis = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Numeric(10, 2))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Qualification(db.Model):
    __tablename__ = "qualifications"

    qualification_id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey("employees.employee_id"), nullable=False)
    type = db.Column(
        db.Enum(
            "Высшее образование",
            "Среднее специальное",
            "Курсы повышения квалификации",
            "Профессиональная переподготовка",
            "Аспирантура",
            name="qualification_type",
        ),
        nullable=False,
    )
    institution = db.Column(db.String(200), nullable=False)
    specialty = db.Column(db.String(100), nullable=False)
    completion_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)