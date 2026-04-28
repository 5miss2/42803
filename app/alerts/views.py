from flask import render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app.alerts import alerts
from app.models import Alert, Inventory, Product, db
from datetime import datetime

@alerts.route('/')
@login_required
def index():
    try:
        alerts_list = Alert.query.order_by(Alert.created_at.desc()).all()
        unread_count = Alert.query.filter_by(is_read=False).count()
        return render_template('alerts/index.html', alerts=alerts_list, unread_count=unread_count)
    except Exception as e:
        flash(f'获取预警列表时发生错误：{str(e)}')
        return render_template('alerts/index.html', alerts=[], unread_count=0)

@alerts.route('/<int:id>/read', methods=['POST'])
@login_required
def mark_as_read(id):
    alert = Alert.query.get_or_404(id)
    
    try:
        if not alert.is_read:
            alert.is_read = True
            alert.read_at = datetime.utcnow()
            db.session.commit()
            flash('预警已标记为已读！')
    except Exception as e:
        db.session.rollback()
        flash(f'标记预警为已读时发生错误：{str(e)}')
    
    return redirect(url_for('alerts.index'))

@alerts.route('/check-low-stock', methods=['POST'])
@login_required
def check_low_stock():
    try:
        low_stock_items = db.session.query(Inventory, Product).join(Product).filter(
            Inventory.quantity <= Product.min_stock
        ).all()
        
        new_alert_count = 0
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
                new_alert_count += 1
        
        db.session.commit()
        
        if new_alert_count > 0:
            flash(f'库存预警检查完成！发现 {new_alert_count} 个新预警。')
        else:
            flash('库存预警检查完成！没有发现新的库存不足预警。')
            
    except Exception as e:
        db.session.rollback()
        flash(f'检查库存预警时发生错误：{str(e)}')
    
    return redirect(url_for('alerts.index'))

@alerts.route('/mark-all-read', methods=['POST'])
@login_required
def mark_all_as_read():
    try:
        unread_count = Alert.query.filter_by(is_read=False).count()
        
        Alert.query.filter_by(is_read=False).update({
            'is_read': True,
            'read_at': datetime.utcnow()
        }, synchronize_session=False)
        
        db.session.commit()
        
        if unread_count > 0:
            flash(f'已将 {unread_count} 条预警标记为已读！')
        else:
            flash('没有未读的预警需要标记。')
            
    except Exception as e:
        db.session.rollback()
        flash(f'标记所有预警为已读时发生错误：{str(e)}')
    
    return redirect(url_for('alerts.index'))
