from flask import render_template, redirect, url_for
from flask_login import login_required, current_user
from app.main import main
from app.models import Warehouse, Product, Inventory, InboundOrder, OutboundOrder, Alert, db
from datetime import datetime, timedelta

@main.route('/')
@login_required
def index():
    warehouse_count = Warehouse.query.count()
    product_count = Product.query.count()
    low_stock_count = db.session.query(db.func.count(Inventory.id)).join(Product).filter(
        Inventory.quantity <= Product.min_stock
    ).scalar() or 0
    
    pending_inbound = InboundOrder.query.filter_by(status='pending').count()
    pending_outbound = OutboundOrder.query.filter_by(status='pending').count()
    unread_alerts = Alert.query.filter_by(is_read=False).count()
    
    recent_inbounds = InboundOrder.query.order_by(InboundOrder.created_at.desc()).limit(5).all()
    recent_outbounds = OutboundOrder.query.order_by(OutboundOrder.created_at.desc()).limit(5).all()
    
    return render_template('index.html', 
                          warehouse_count=warehouse_count,
                          product_count=product_count,
                          low_stock_count=low_stock_count,
                          pending_inbound=pending_inbound,
                          pending_outbound=pending_outbound,
                          unread_alerts=unread_alerts,
                          recent_inbounds=recent_inbounds,
                          recent_outbounds=recent_outbounds)

@main.route('/dashboard')
@login_required
def dashboard():
    return redirect(url_for('main.index'))
