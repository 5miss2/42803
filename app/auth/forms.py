from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectField
from wtforms.validators import DataRequired, Length, Email, Regexp, EqualTo, Optional
from wtforms import ValidationError
from app.models import User

class LoginForm(FlaskForm):
    username = StringField('用户名', validators=[DataRequired(), Length(1, 64)])
    password = PasswordField('密码', validators=[DataRequired()])
    remember_me = BooleanField('记住我')
    submit = SubmitField('登录')

class RegistrationForm(FlaskForm):
    username = StringField('用户名', validators=[
        DataRequired(), Length(1, 64),
        Regexp('^[A-Za-z][A-Za-z0-9_.]*$', 0,
               '用户名只能包含字母、数字、点和下划线')
    ])
    password = PasswordField('密码', validators=[
        DataRequired(), EqualTo('password2', message='密码必须一致。')
    ])
    password2 = PasswordField('确认密码', validators=[DataRequired()])
    submit = SubmitField('注册')

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('用户名已被使用。')

class UserCreateForm(FlaskForm):
    username = StringField('用户名', validators=[
        DataRequired(), Length(1, 64),
        Regexp('^[A-Za-z][A-Za-z0-9_.]*$', 0,
               '用户名只能包含字母、数字、点和下划线')
    ])
    password = PasswordField('密码', validators=[
        DataRequired(), EqualTo('password2', message='密码必须一致。')
    ])
    password2 = PasswordField('确认密码', validators=[DataRequired()])
    role = SelectField('角色', validators=[DataRequired()], 
                       choices=[('user', '普通用户'), ('manager', '仓库管理员'), ('admin', '管理员')])
    submit = SubmitField('创建')

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('用户名已被使用。')

class UserEditForm(FlaskForm):
    role = SelectField('角色', validators=[DataRequired()],
                       choices=[('user', '普通用户'), ('manager', '仓库管理员'), ('admin', '管理员')])
    is_active = BooleanField('是否启用', default=True)
    submit = SubmitField('保存')

class UserPasswordForm(FlaskForm):
    password = PasswordField('新密码', validators=[
        DataRequired(), EqualTo('password2', message='密码必须一致。')
    ])
    password2 = PasswordField('确认新密码', validators=[DataRequired()])
    submit = SubmitField('修改密码')
