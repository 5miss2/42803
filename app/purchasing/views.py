from flask import render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app.purchasing import purchasing
from app.models import PurchaseRequest, PurchaseRequestItem, Warehouse, Product, Supplier, db
from app.purchasing.forms import PurchaseRequestForm
from datetime import datetime

@purchasing.route('/')
@login_required
def index():
    try:
        requests = PurchaseRequest.query.order_by(PurchaseRequest.created_at.desc()).all()
        return render_template('purchasing/index.html', requests=requests)
    except Exception as e:
        flash(f'获取采购申请列表时发生错误：{str(e)}')
        return render_template('purchasing/index.html', requests=[])

@purchasing.route('/add', methods=['GET', 'POST'])
@login_required
def add_request():
    form = PurchaseRequestForm()
    
    warehouses = Warehouse.query.all()
    if not warehouses:
        flash('请先添加仓库！')
        return redirect(url_for('inventory.warehouses'))
    
    form.warehouse_id.choices = [(w.id, w.name) for w in warehouses]
    
    if form.validate_on_submit():
        try:
            request = PurchaseRequest(
                request_number='PR' + datetime.now().strftime('%Y%m%d%H%M%S') + str(datetime.now().microsecond)[:3],
                warehouse_id=form.warehouse_id.data,
                status='pending',
                created_by=current_user.id,
                remarks=form.remarks.data
            )
            db.session.add(request)
            db.session.commit()
            flash(f'采购申请 {request.request_number} 创建成功！')
            return redirect(url_for('purchasing.index'))
        except Exception as e:
            db.session.rollback()
            flash(f'创建采购申请时发生错误：{str(e)}')
    
    return render_template('purchasing/form.html', form=form, title='创建采购申请')

@purchasing.route('/<int:id>/approve', methods=['POST'])
@login_required
def approve_request(id):
    request = PurchaseRequest.query.get_or_404(id)
    
    if request.status != 'pending':
        flash('采购申请状态不正确，无法审核！')
        return redirect(url_for('purchasing.index'))
    
    try:
        request.status = 'approved'
        request.approved_by = current_user.id
        request.approved_at = datetime.utcnow()
        db.session.commit()
        flash('采购申请审核通过！')
    except Exception as e:
        db.session.rollback()
        flash(f'审核采购申请时发生错误：{str(e)}')
    
    return redirect(url_for('purchasing.index'))

@purchasing.route('/<int:id>/reject', methods=['POST'])
@login_required
def reject_request(id):
    request = PurchaseRequest.query.get_or_404(id)
    
    if request.status != 'pending':
        flash('采购申请状态不正确，无法操作！')
        return redirect(url_for('purchasing.index'))
    
    try:
        request.status = 'rejected'
        request.approved_by = current_user.id
        request.approved_at = datetime.utcnow()
        db.session.commit()
        flash('采购申请已拒绝！')
    except Exception as e:
        db.session.rollback()
        flash(f'拒绝采购申请时发生错误：{str(e)}')
    
    return redirect(url_for('purchasing.index'))
