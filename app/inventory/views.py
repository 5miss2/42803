from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.inventory import inventory
from app.models import (
    Warehouse, Location, Category, Product, Supplier, 
    Inventory, InboundOrder, InboundItem, OutboundOrder, 
    OutboundItem, StockCheck, StockCheckItem, db
)
from app.inventory.forms import (
    WarehouseForm, LocationForm, CategoryForm, ProductForm, 
    SupplierForm, InboundOrderForm, OutboundOrderForm, StockCheckForm
)
from datetime import datetime

@inventory.route('/warehouses')
@login_required
def warehouses():
    warehouses = Warehouse.query.all()
    return render_template('inventory/warehouses.html', warehouses=warehouses)

@inventory.route('/warehouses/add', methods=['GET', 'POST'])
@login_required
def add_warehouse():
    form = WarehouseForm()
    if form.validate_on_submit():
        warehouse = Warehouse(
            name=form.name.data,
            location=form.location.data,
            description=form.description.data
        )
        db.session.add(warehouse)
        db.session.commit()
        flash('仓库添加成功！')
        return redirect(url_for('inventory.warehouses'))
    return render_template('inventory/warehouse_form.html', form=form, title='添加仓库')

@inventory.route('/warehouses/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_warehouse(id):
    warehouse = Warehouse.query.get_or_404(id)
    form = WarehouseForm(obj=warehouse)
    if form.validate_on_submit():
        warehouse.name = form.name.data
        warehouse.location = form.location.data
        warehouse.description = form.description.data
        db.session.commit()
        flash('仓库更新成功！')
        return redirect(url_for('inventory.warehouses'))
    return render_template('inventory/warehouse_form.html', form=form, title='编辑仓库')

@inventory.route('/locations')
@login_required
def locations():
    locations = Location.query.all()
    return render_template('inventory/locations.html', locations=locations)

@inventory.route('/locations/add', methods=['GET', 'POST'])
@login_required
def add_location():
    form = LocationForm()
    
    warehouses = Warehouse.query.all()
    if not warehouses:
        flash('请先添加仓库！')
        return redirect(url_for('inventory.warehouses'))
    
    form.warehouse_id.choices = [(w.id, w.name) for w in warehouses]
    
    if form.validate_on_submit():
        try:
            existing_location = Location.query.filter_by(code=form.code.data).first()
            if existing_location:
                flash(f'货位编码 {form.code.data} 已存在！')
                return render_template('inventory/location_form.html', form=form, title='添加货位')
            
            location = Location(
                code=form.code.data.strip().upper() if form.code.data else '',
                name=form.name.data,
                warehouse_id=form.warehouse_id.data,
                description=form.description.data
            )
            db.session.add(location)
            db.session.commit()
            flash('货位添加成功！')
            return redirect(url_for('inventory.locations'))
        except Exception as e:
            db.session.rollback()
            flash(f'添加货位时发生错误：{str(e)}')
    
    return render_template('inventory/location_form.html', form=form, title='添加货位')

@inventory.route('/categories')
@login_required
def categories():
    categories = Category.query.all()
    return render_template('inventory/categories.html', categories=categories)

@inventory.route('/categories/add', methods=['GET', 'POST'])
@login_required
def add_category():
    form = CategoryForm()
    if form.validate_on_submit():
        category = Category(
            name=form.name.data,
            description=form.description.data
        )
        db.session.add(category)
        db.session.commit()
        flash('分类添加成功！')
        return redirect(url_for('inventory.categories'))
    return render_template('inventory/category_form.html', form=form, title='添加分类')

@inventory.route('/products')
@login_required
def products():
    products = Product.query.all()
    return render_template('inventory/products.html', products=products)

@inventory.route('/products/add', methods=['GET', 'POST'])
@login_required
def add_product():
    form = ProductForm()
    
    categories = Category.query.all()
    if not categories:
        flash('请先添加商品分类！')
        return redirect(url_for('inventory.categories'))
    
    form.category_id.choices = [(c.id, c.name) for c in categories]
    
    if form.validate_on_submit():
        try:
            existing_product = Product.query.filter_by(sku=form.sku.data).first()
            if existing_product:
                flash(f'SKU {form.sku.data} 已存在！')
                return render_template('inventory/product_form.html', form=form, title='添加商品')
            
            if form.min_stock.data and form.max_stock.data:
                if form.min_stock.data > form.max_stock.data:
                    flash('最小库存不能大于最大库存！')
                    return render_template('inventory/product_form.html', form=form, title='添加商品')
            
            product = Product(
                sku=form.sku.data.strip().upper() if form.sku.data else '',
                name=form.name.data.strip() if form.name.data else '',
                category_id=form.category_id.data,
                unit=form.unit.data,
                description=form.description.data,
                min_stock=form.min_stock.data or 0,
                max_stock=form.max_stock.data or 0,
                price=form.price.data or 0.0
            )
            db.session.add(product)
            db.session.commit()
            flash('商品添加成功！')
            return redirect(url_for('inventory.products'))
        except Exception as e:
            db.session.rollback()
            flash(f'添加商品时发生错误：{str(e)}')
    
    return render_template('inventory/product_form.html', form=form, title='添加商品')

@inventory.route('/suppliers')
@login_required
def suppliers():
    suppliers = Supplier.query.all()
    return render_template('inventory/suppliers.html', suppliers=suppliers)

@inventory.route('/suppliers/add', methods=['GET', 'POST'])
@login_required
def add_supplier():
    form = SupplierForm()
    if form.validate_on_submit():
        supplier = Supplier(
            name=form.name.data,
            contact_person=form.contact_person.data,
            phone=form.phone.data,
            email=form.email.data,
            address=form.address.data,
            description=form.description.data
        )
        db.session.add(supplier)
        db.session.commit()
        flash('供应商添加成功！')
        return redirect(url_for('inventory.suppliers'))
    return render_template('inventory/supplier_form.html', form=form, title='添加供应商')

@inventory.route('/inventory')
@login_required
def inventory_list():
    inventory_items = Inventory.query.all()
    return render_template('inventory/inventory_list.html', inventory_items=inventory_items)

@inventory.route('/inbound')
@login_required
def inbound_orders():
    orders = InboundOrder.query.all()
    return render_template('inventory/inbound_orders.html', orders=orders)

@inventory.route('/inbound/add', methods=['GET', 'POST'])
@login_required
def add_inbound_order():
    form = InboundOrderForm()
    
    suppliers = Supplier.query.all()
    warehouses = Warehouse.query.all()
    
    if not suppliers:
        flash('请先添加供应商！')
        return redirect(url_for('inventory.suppliers'))
    
    if not warehouses:
        flash('请先添加仓库！')
        return redirect(url_for('inventory.warehouses'))
    
    form.supplier_id.choices = [(s.id, s.name) for s in suppliers]
    form.warehouse_id.choices = [(w.id, w.name) for w in warehouses]
    
    if form.validate_on_submit():
        try:
            order = InboundOrder(
                order_number='IN' + datetime.now().strftime('%Y%m%d%H%M%S') + str(datetime.now().microsecond)[:3],
                supplier_id=form.supplier_id.data,
                warehouse_id=form.warehouse_id.data,
                status='pending',
                created_by=current_user.id,
                remarks=form.remarks.data
            )
            db.session.add(order)
            db.session.commit()
            flash(f'入库单 {order.order_number} 创建成功！')
            return redirect(url_for('inventory.inbound_orders'))
        except Exception as e:
            db.session.rollback()
            flash(f'创建入库单时发生错误：{str(e)}')
    
    return render_template('inventory/inbound_form.html', form=form, title='创建入库单')

@inventory.route('/inbound/<int:id>/approve', methods=['POST'])
@login_required
def approve_inbound_order(id):
    order = InboundOrder.query.get_or_404(id)
    if order.status != 'pending':
        flash('入库单状态不正确，无法审核！')
        return redirect(url_for('inventory.inbound_orders'))
    
    try:
        order.status = 'approved'
        order.approved_by = current_user.id
        order.approved_at = datetime.utcnow()
        
        for item in order.items:
            if item.quantity <= 0:
                product = Product.query.get(item.product_id)
                product_name = product.name if product else '未知商品'
                flash(f'商品 {product_name} 的入库数量必须大于0')
                db.session.rollback()
                return redirect(url_for('inventory.inbound_orders'))
            
            inventory = Inventory.query.filter_by(
                product_id=item.product_id,
                warehouse_id=order.warehouse_id,
                location_id=item.location_id,
                batch_number=item.batch_number
            ).with_for_update().first()
            
            if inventory:
                inventory.quantity += item.quantity
            else:
                inventory = Inventory(
                    product_id=item.product_id,
                    warehouse_id=order.warehouse_id,
                    location_id=item.location_id,
                    quantity=item.quantity,
                    batch_number=item.batch_number,
                    expiry_date=item.expiry_date
                )
                db.session.add(inventory)
        
        db.session.commit()
        flash('入库单审核通过，库存已更新！')
        
    except Exception as e:
        db.session.rollback()
        flash(f'审核入库单时发生错误：{str(e)}')
        return redirect(url_for('inventory.inbound_orders'))
    
    return redirect(url_for('inventory.inbound_orders'))

@inventory.route('/outbound')
@login_required
def outbound_orders():
    orders = OutboundOrder.query.all()
    return render_template('inventory/outbound_orders.html', orders=orders)

@inventory.route('/outbound/add', methods=['GET', 'POST'])
@login_required
def add_outbound_order():
    form = OutboundOrderForm()
    
    warehouses = Warehouse.query.all()
    
    if not warehouses:
        flash('请先添加仓库！')
        return redirect(url_for('inventory.warehouses'))
    
    form.warehouse_id.choices = [(w.id, w.name) for w in warehouses]
    
    if form.validate_on_submit():
        try:
            order = OutboundOrder(
                order_number='OUT' + datetime.now().strftime('%Y%m%d%H%M%S') + str(datetime.now().microsecond)[:3],
                warehouse_id=form.warehouse_id.data,
                status='pending',
                created_by=current_user.id,
                remarks=form.remarks.data
            )
            db.session.add(order)
            db.session.commit()
            flash(f'出库单 {order.order_number} 创建成功！')
            return redirect(url_for('inventory.outbound_orders'))
        except Exception as e:
            db.session.rollback()
            flash(f'创建出库单时发生错误：{str(e)}')
    
    return render_template('inventory/outbound_form.html', form=form, title='创建出库单')

@inventory.route('/outbound/<int:id>/approve', methods=['POST'])
@login_required
def approve_outbound_order(id):
    order = OutboundOrder.query.get_or_404(id)
    if order.status != 'pending':
        flash('出库单状态不正确，无法审核！')
        return redirect(url_for('inventory.outbound_orders'))
    
    try:
        for item in order.items:
            inventory = Inventory.query.filter_by(
                product_id=item.product_id,
                warehouse_id=order.warehouse_id,
                location_id=item.location_id,
                batch_number=item.batch_number
            ).with_for_update().first()
            
            if not inventory or inventory.quantity < item.quantity:
                product = Product.query.get(item.product_id)
                product_name = product.name if product else '未知商品'
                flash(f'商品 {product_name} 库存不足，当前库存：{inventory.quantity if inventory else 0}，需要：{item.quantity}')
                db.session.rollback()
                return redirect(url_for('inventory.outbound_orders'))
        
        order.status = 'approved'
        order.approved_by = current_user.id
        order.approved_at = datetime.utcnow()
        
        for item in order.items:
            inventory = Inventory.query.filter_by(
                product_id=item.product_id,
                warehouse_id=order.warehouse_id,
                location_id=item.location_id,
                batch_number=item.batch_number
            ).first()
            inventory.quantity -= item.quantity
            
            if inventory.quantity < 0:
                product = Product.query.get(item.product_id)
                product_name = product.name if product else '未知商品'
                flash(f'商品 {product_name} 库存不足，无法完成出库！')
                db.session.rollback()
                return redirect(url_for('inventory.outbound_orders'))
        
        db.session.commit()
        flash('出库单审核通过，库存已更新！')
        
    except Exception as e:
        db.session.rollback()
        flash(f'审核出库单时发生错误：{str(e)}')
        return redirect(url_for('inventory.outbound_orders'))
    
    return redirect(url_for('inventory.outbound_orders'))

@inventory.route('/stock-check')
@login_required
def stock_checks():
    checks = StockCheck.query.all()
    return render_template('inventory/stock_checks.html', checks=checks)

@inventory.route('/stock-check/add', methods=['GET', 'POST'])
@login_required
def add_stock_check():
    form = StockCheckForm()
    form.warehouse_id.choices = [(w.id, w.name) for w in Warehouse.query.all()]
    
    if form.validate_on_submit():
        check = StockCheck(
            check_number='SC' + datetime.now().strftime('%Y%m%d%H%M%S'),
            warehouse_id=form.warehouse_id.data,
            status='pending',
            created_by=current_user.id,
            remarks=form.remarks.data
        )
        db.session.add(check)
        db.session.commit()
        flash('库存盘点单创建成功！')
        return redirect(url_for('inventory.stock_checks'))
    
    return render_template('inventory/stock_check_form.html', form=form, title='创建库存盘点单')
