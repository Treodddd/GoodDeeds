from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateTimeLocalField, IntegerField, FileField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange
from models import Category


class InitiativeForm(FlaskForm):
    title = StringField("Назва ініціативи", validators=[
        DataRequired(message="Вкажіть назву"), Length(max=160)
    ])
    short_description = StringField("Короткий опис", validators=[
        DataRequired(message="Вкажіть короткий опис"), Length(max=240)
    ])
    category_id = SelectField("Категорія", coerce=int, validators=[
        DataRequired(message="Оберіть категорію")
    ])
    city = StringField("Місто", validators=[DataRequired(message="Вкажіть місто"), Length(max=80)])
    location = StringField("Місце проведення", validators=[
        DataRequired(message="Вкажіть місце проведення"), Length(max=200)
    ])
    event_date = DateTimeLocalField("Дата та час", format="%Y-%m-%dT%H:%M",
                                    validators=[DataRequired(message="Вкажіть дату та час")])
    volunteers_needed = IntegerField("Кількість волонтерів", validators=[
        DataRequired(message="Вкажіть кількість"), NumberRange(min=1, message="Мінімум 1 волонтер")
    ])
    description = TextAreaField("Опис", validators=[
        DataRequired(message="Додайте опис")
    ])
    image = FileField("Зображення")
    submit = SubmitField("Опублікувати ініціативу")

    def set_categories(self):
        self.category_id.choices = [(c.id, c.name) for c in Category.query.order_by(Category.name).all()]
