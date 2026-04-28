from flask import render_template, request
from flask_login import login_required
from app.reports import reports
from app.models import (
    Warehouse, Product, Inventory, InboundOrder, OutboundOrder, 
    InboundItem, OutboundItem, db
)
from datetime import datetime, timedelta
from sqlalchemy import func

@reports.route('/')
@login_required
def index():
    return render_template('reports/index.html')

@reports.route('/inventory')
@login_required
def inventory_report():
    inventory_items = db.session.query(
        Inventory, Product, Warehouse, Location
    ).join(Product).join(Warehouse).join(Location).all()
    
    total_value = sum(item.quantity * product.price for item, product, _, _ in inventory_items)
    
    return render_template('reports/inventory_report.html', 
                          inventory_items=inventory_items,
                          total_value=total_value)

@reports.route('/inbound')
@login_required
def inbound_report():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = InboundOrder.query
    
    if start_date:
        start = datetime.strptime(start_date, '%Y-%m-%d')
        query = query.filter(InboundOrder.created_at >= start)
    if end_date:
        end = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
        query = query.filter(InboundOrder.created_at < end)
    
    orders = query.order_by(InboundOrder.created_at.desc()).all()
    
    total_quantity = db.session.query(func.sum(InboundItem.quantity)).join(InboundOrder)
    if start_date:
        total_quantity = total_quantity.filter(InboundOrder.created_at >= start)
    if end_date:
        total_quantity = total_quantity.filter(InboundOrder.created_at < end)
    total_quantity = total_quantity.scalar() or 0
    
    return render_template('reports/inbound_report.html', 
                          orders=orders,
                          total_quantity=total_quantity,
                          start_date=start_date,
                          end_date=end_date)

@reports.route('/outbound')
@login_required
def outbound_report():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = OutboundOrder.query
    
    if start_date:
        start = datetime.strptime(start_date, '%Y-%m-%d')
        query = query.filter(OutboundOrder.created_at >= start)
    if end_date:
        end = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
        query = query.filter(OutboundOrder.created_at < end)
    
    orders = query.order_by(OutboundOrder.created_at.desc()).all()
    
    total_quantity = db.session.query(func.sum(OutboundItem.quantity)).join(OutboundOrder)
    if start_date:
        total_quantity = total_quantity.filter(OutboundOrder.created_at >= start)
    if end_date:
        total_quantity = total_quantity.filter(OutboundOrder.created_at < end)
    total_quantity = total_quantity.scalar() or 0
    
    return render_template('reports/outbound_report.html', 
                          orders=orders,
                          total_quantity=total_quantity,
                          start_date=start_date,
                          end_date=end_date)

@reports.route('/stock-value')
@login_required
def stock_value_report():
    warehouse_stats = db.session.query(
        Warehouse.id,
        Warehouse.name,
        func.count(Inventory.id).label('item_count'),
        func.sum(Inventory.quantity * Product.price).label('total_value')
    ).select_from(Warehouse).join(Inventory).join(Product).group_by(Warehouse.id, Warehouse.name).all()
    
    category_stats = db.session.query(
        Product.category_id,
        func.sum(Inventory.quantity * Product.price).label('total_value')
    ).select_from(Product).join(Inventory).group_by(Product.category_id).all()
    
    return render_template('reports/stock_value_report.html', 
                          warehouse_stats=warehouse_stats,
                          category_stats=category_stats)
