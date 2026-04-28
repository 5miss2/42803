from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user

def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('请先登录。')
                return redirect(url_for('auth.login'))
            if current_user.role != role:
                flash('您没有权限执行此操作。')
                return redirect(url_for('main.index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def admin_required(f):
    return role_required('admin')(f)

def generate_order_number(prefix):
    from datetime import datetime
    import random
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_suffix = ''.join([str(random.randint(0, 9)) for _ in range(4)])
    return f'{prefix}{timestamp}{random_suffix}'

def validate_quantity(quantity, min_value=1, max_value=None):
    if not isinstance(quantity, int):
        return False, '数量必须是整数'
    if quantity < min_value:
        return False, f'数量必须大于等于 {min_value}'
    if max_value and quantity > max_value:
        return False, f'数量必须小于等于 {max_value}'
    return True, None
