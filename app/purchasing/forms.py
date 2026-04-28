from flask_wtf import FlaskForm
from wtforms import SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Optional

class PurchaseRequestForm(FlaskForm):
    warehouse_id = SelectField('申请仓库', validators=[DataRequired()], coerce=int)
    remarks = TextAreaField('备注', validators=[Optional()])
    submit = SubmitField('提交')
