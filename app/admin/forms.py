from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, Length, Optional

class HRUserCreateForm(FlaskForm):
    username = StringField("Логин", validators=[DataRequired(), Length(min=3, max=50)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Пароль", validators=[DataRequired(), Length(min=6, max=128)])
    employee_id = SelectField("Сотрудник (необязательно)", coerce=int, choices=[(0, "— без привязки —")])
    submit = SubmitField("Создать HR")

class HRUserUpdateForm(FlaskForm):
    username = StringField("Логин", validators=[DataRequired(), Length(min=3, max=50)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Новый пароль (опционально)", validators=[Optional(), Length(min=6, max=128)])
    employee_id = SelectField("Сотрудник (необязательно)", coerce=int, choices=[(0, "— без привязки —")])
    submit = SubmitField("Сохранить")