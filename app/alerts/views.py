from flask import render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app.alerts import alerts
from app.models import Alert, Inventory, Product, db
from datetime import datetime

@alerts.route('/')
@login_required
def index():
    alerts_list = Alert.query.order_by(Alert.created_at.desc()).all()
    unread_count = Alert.query.filter_by(is_read=False).count()
    return render_template('alerts/index.html', alerts=alerts_list, unread_count=unread_count)

@alerts.route('/<int:id>/read', methods=['POST'])
@login_required
def mark_as_read(id):
    alert = Alert.query.get_or_404(id)
    if not alert.is_read:
        alert.is_read = True
        alert.read_at = datetime.utcnow()
        db.session.commit()
        flash('预警已标记为已读！')
    
    return redirect(url_for('alerts.index'))

@alerts.route('/check-low-stock', methods=['POST'])
@login_required
def check_low_stock():
    low_stock_items = db.session.query(Inventory, Product).join(Product).filter(
        Inventory.quantity <= Product.min_stock
    ).all()
    
    for inventory, product in low_stock_items:
        existing_alert = Alert.query.filter_by(
            type='low_stock',
            product_id=product.id,
            warehouse_id=inventory.warehouse_id,
            is_read=False
        ).first()
        
        if not existing_alert:
            alert = Alert(
                type='low_stock',
                title=f'{product.name} 库存不足',
                message=f'商品 {product.name} (SKU: {product.sku}) 当前库存为 {inventory.quantity}，低于最小库存 {product.min_stock}',
                product_id=product.id,
                warehouse_id=inventory.warehouse_id
            )
            db.session.add(alert)
    
    db.session.commit()
    flash('库存预警检查完成！')
    return redirect(url_for('alerts.index'))

@alerts.route('/mark-all-read', methods=['POST'])
@login_required
def mark_all_as_read():
    Alert.query.filter_by(is_read=False).update({
        'is_read': True,
        'read_at': datetime.utcnow()
    })
    db.session.commit()
    flash('所有预警已标记为已读！')
    return redirect(url_for('alerts.index'))
