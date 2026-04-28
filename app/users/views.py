from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.users import users
from app.models import User, db
from app.auth.forms import UserCreateForm, UserEditForm, UserPasswordForm
from app.utils import admin_required
from datetime import datetime

@users.route('/')
@login_required
@admin_required
def index():
    try:
        users_list = User.query.order_by(User.created_at.desc()).all()
        return render_template('users/index.html', users=users_list)
    except Exception as e:
        flash(f'获取用户列表时发生错误：{str(e)}')
        return render_template('users/index.html', users=[])

@users.route('/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_user():
    form = UserCreateForm()
    
    if form.validate_on_submit():
        try:
            user = User(
                username=form.username.data,
                password=form.password.data,
                role=form.role.data,
                is_active=True
            )
            db.session.add(user)
            db.session.commit()
            flash(f'用户 {user.username} 创建成功！')
            return redirect(url_for('users.index'))
        except Exception as e:
            db.session.rollback()
            flash(f'创建用户时发生错误：{str(e)}')
    
    return render_template('users/form.html', form=form, title='创建用户')

@users.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(id):
    user = User.query.get_or_404(id)
    
    if user.id == current_user.id:
        flash('您不能编辑自己的账户！')
        return redirect(url_for('users.index'))
    
    form = UserEditForm(obj=user)
    
    if form.validate_on_submit():
        try:
            user.role = form.role.data
            user.is_active = form.is_active.data
            db.session.commit()
            flash(f'用户 {user.username} 信息更新成功！')
            return redirect(url_for('users.index'))
        except Exception as e:
            db.session.rollback()
            flash(f'更新用户信息时发生错误：{str(e)}')
    
    return render_template('users/edit.html', form=form, user=user, title='编辑用户')

@users.route('/<int:id>/reset-password', methods=['GET', 'POST'])
@login_required
@admin_required
def reset_password(id):
    user = User.query.get_or_404(id)
    form = UserPasswordForm()
    
    if form.validate_on_submit():
        try:
            user.password = form.password.data
            db.session.commit()
            flash(f'用户 {user.username} 密码重置成功！')
            return redirect(url_for('users.index'))
        except Exception as e:
            db.session.rollback()
            flash(f'重置密码时发生错误：{str(e)}')
    
    return render_template('users/reset_password.html', form=form, user=user, title='重置密码')

@users.route('/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(id):
    user = User.query.get_or_404(id)
    
    if user.id == current_user.id:
        flash('您不能删除自己的账户！')
        return redirect(url_for('users.index'))
    
    try:
        username = user.username
        db.session.delete(user)
        db.session.commit()
        flash(f'用户 {username} 删除成功！')
    except Exception as e:
        db.session.rollback()
        flash(f'删除用户时发生错误：{str(e)}')
    
    return redirect(url_for('users.index'))
