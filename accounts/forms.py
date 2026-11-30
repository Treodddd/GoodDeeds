from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, Optional
from models import User


class LoginForm(FlaskForm):
    email = StringField("Електронна пошта", validators=[
        DataRequired(message="Вкажіть електронну пошту"),
        Email(message="Введіть коректну пошту")
    ])
    password = PasswordField("Пароль", validators=[
        DataRequired(message="Вкажіть пароль")
    ])
    remember = BooleanField("Запам'ятати мене")
    submit = SubmitField("Увійти")


class RegisterForm(FlaskForm):
    first_name = StringField("Ім'я", validators=[
        DataRequired(message="Вкажіть ім'я"), Length(min=2, max=60, message="Ім'я має містити від 2 до 60 символів")
    ])
    last_name = StringField("Прізвище", validators=[
        DataRequired(message="Вкажіть прізвище"), Length(min=2, max=60, message="Прізвище має містити від 2 до 60 символів")
    ])
    email = StringField("Електронна пошта", validators=[
        DataRequired(message="Вкажіть електронну пошту"), Email(message="Введіть коректну пошту")
    ])
    password = PasswordField("Пароль", validators=[
        DataRequired(message="Придумайте пароль"), Length(min=8, message="Пароль має містити щонайменше 8 символів")
    ])
    password2 = PasswordField("Підтвердження пароля", validators=[
        DataRequired(message="Повторіть пароль"), EqualTo("password", message="Паролі не збігаються")
    ])
    submit = SubmitField("Зареєструватися")

    def validate_first_name(self, field):
        field.data = field.data.strip()
        if len(field.data) < 2:
            raise ValidationError("Ім'я занадто коротке")

    def validate_last_name(self, field):
        field.data = field.data.strip()
        if len(field.data) < 2:
            raise ValidationError("Прізвище занадто коротке")

    def validate_email(self, field):
        field.data = field.data.strip().lower()
        if User.query.filter_by(email=field.data).first():
            raise ValidationError("Користувач з такою поштою вже існує")


class ProfileForm(FlaskForm):
    first_name = StringField("Ім'я", validators=[
        DataRequired(message="Вкажіть ім'я"), Length(min=2, max=60)
    ])
    last_name = StringField("Прізвище", validators=[
        DataRequired(message="Вкажіть прізвище"), Length(min=2, max=60)
    ])
    city = StringField("Місто", validators=[Optional(), Length(max=80)])
    bio = StringField("Про себе", validators=[Optional(), Length(max=300)])
    avatar_color = StringField("Колір аватара", validators=[
        Optional(), Length(min=7, max=7, message="Вкажіть HEX-колір")
    ])
    submit = SubmitField("Зберегти")

    def validate_avatar_color(self, field):
        value = (field.data or "").strip()
        if value and (len(value) != 7 or not value.startswith("#") or
                      any(ch not in "0123456789abcdefABCDEF" for ch in value[1:])):
            raise ValidationError("Некоректний HEX-колір")
