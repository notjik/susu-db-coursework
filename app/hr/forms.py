from datetime import date
from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, DateField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, Optional

class EmployeeCreateForm(FlaskForm):
    last_name = StringField("Фамилия", validators=[DataRequired(), Length(max=50)])
    first_name = StringField("Имя", validators=[DataRequired(), Length(max=50)])
    middle_name = StringField("Отчество", validators=[Optional(), Length(max=50)])
    birth_year = IntegerField("Год рождения", validators=[DataRequired(), NumberRange(min=1900, max=2010)])
    staffing_id = SelectField("Штатная позиция", coerce=int, validators=[DataRequired()])
    hire_date = DateField("Дата приема", default=date.today, validators=[DataRequired()])
    submit = SubmitField("Создать сотрудника")

class EmployeeEditForm(FlaskForm):
    last_name = StringField("Фамилия", validators=[DataRequired(), Length(max=50)])
    first_name = StringField("Имя", validators=[DataRequired(), Length(max=50)])
    middle_name = StringField("Отчество", validators=[Optional(), Length(max=50)])
    birth_year = IntegerField("Год рождения", validators=[DataRequired(), NumberRange(min=1900, max=2010)])
    hire_date = DateField("Дата приема", validators=[DataRequired()])
    staffing_id = SelectField("Штатная позиция", coerce=int, validators=[DataRequired()])
    submit = SubmitField("Сохранить изменения")