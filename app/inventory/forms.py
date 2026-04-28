from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, IntegerField, FloatField, BooleanField, SubmitField, SelectField, DateField
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from datetime import date

class WarehouseForm(FlaskForm):
    name = StringField('仓库名称', validators=[DataRequired(), Length(1, 100)])
    location = StringField('地址', validators=[Optional(), Length(1, 200)])
    description = TextAreaField('描述', validators=[Optional()])
    submit = SubmitField('提交')

class LocationForm(FlaskForm):
    code = StringField('货位编码', validators=[DataRequired(), Length(1, 50)])
    name = StringField('货位名称', validators=[Optional(), Length(1, 100)])
    warehouse_id = SelectField('所属仓库', validators=[DataRequired()], coerce=int)
    description = TextAreaField('描述', validators=[Optional()])
    submit = SubmitField('提交')

class CategoryForm(FlaskForm):
    name = StringField('分类名称', validators=[DataRequired(), Length(1, 100)])
    description = TextAreaField('描述', validators=[Optional()])
    submit = SubmitField('提交')

class ProductForm(FlaskForm):
    sku = StringField('SKU', validators=[DataRequired(), Length(1, 50)])
    name = StringField('商品名称', validators=[DataRequired(), Length(1, 200)])
    category_id = SelectField('分类', validators=[DataRequired()], coerce=int)
    unit = StringField('单位', validators=[Optional(), Length(1, 50)])
    description = TextAreaField('描述', validators=[Optional()])
    min_stock = IntegerField('最小库存', validators=[Optional(), NumberRange(min=0)], default=0)
    max_stock = IntegerField('最大库存', validators=[Optional(), NumberRange(min=0)], default=0)
    price = FloatField('价格', validators=[Optional(), NumberRange(min=0)], default=0.0)
    submit = SubmitField('提交')

class SupplierForm(FlaskForm):
    name = StringField('供应商名称', validators=[DataRequired(), Length(1, 200)])
    contact_person = StringField('联系人', validators=[Optional(), Length(1, 100)])
    phone = StringField('电话', validators=[Optional(), Length(1, 50)])
    email = StringField('邮箱', validators=[Optional(), Length(1, 100)])
    address = StringField('地址', validators=[Optional(), Length(1, 300)])
    description = TextAreaField('描述', validators=[Optional()])
    submit = SubmitField('提交')

class InboundOrderForm(FlaskForm):
    supplier_id = SelectField('供应商', validators=[DataRequired()], coerce=int)
    warehouse_id = SelectField('入库仓库', validators=[DataRequired()], coerce=int)
    remarks = TextAreaField('备注', validators=[Optional()])
    submit = SubmitField('提交')

class InboundItemForm(FlaskForm):
    product_id = SelectField('商品', validators=[DataRequired()], coerce=int)
    location_id = SelectField('货位', validators=[DataRequired()], coerce=int)
    quantity = IntegerField('数量', validators=[DataRequired(), NumberRange(min=1)])
    batch_number = StringField('批次号', validators=[Optional(), Length(1, 100)])
    expiry_date = DateField('有效期', validators=[Optional()])
    unit_price = FloatField('单价', validators=[Optional(), NumberRange(min=0)], default=0.0)
    submit = SubmitField('添加')

class OutboundOrderForm(FlaskForm):
    warehouse_id = SelectField('出库仓库', validators=[DataRequired()], coerce=int)
    remarks = TextAreaField('备注', validators=[Optional()])
    submit = SubmitField('提交')

class OutboundItemForm(FlaskForm):
    product_id = SelectField('商品', validators=[DataRequired()], coerce=int)
    location_id = SelectField('货位', validators=[DataRequired()], coerce=int)
    quantity = IntegerField('数量', validators=[DataRequired(), NumberRange(min=1)])
    batch_number = StringField('批次号', validators=[Optional(), Length(1, 100)])
    unit_price = FloatField('单价', validators=[Optional(), NumberRange(min=0)], default=0.0)
    submit = SubmitField('添加')

class StockCheckForm(FlaskForm):
    warehouse_id = SelectField('盘点仓库', validators=[DataRequired()], coerce=int)
    remarks = TextAreaField('备注', validators=[Optional()])
    submit = SubmitField('提交')

class StockCheckItemForm(FlaskForm):
    actual_quantity = IntegerField('实际数量', validators=[DataRequired(), NumberRange(min=0)])
    remarks = TextAreaField('备注', validators=[Optional()])
    submit = SubmitField('保存')
