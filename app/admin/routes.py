from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from functools import wraps
from datetime import datetime, timedelta, timezone
from app import db
from app.models import User, Product, Category, Order
from app.forms import ProductForm, CategoryForm
from app.admin import admin_bp
from werkzeug.utils import secure_filename
import os


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total_users = User.query.count()
    total_products = Product.query.count()
    total_orders = Order.query.count()
    pending_orders = Order.query.filter_by(status='Pending').count()

    stats = {
        'users': total_users,
        'products': total_products,
        'orders': total_orders,
        'pending_orders': pending_orders
    }
    return render_template('admin/dashboard.html', title='Admin Dashboard', stats=stats)


@admin_bp.route('/products')
@login_required
@admin_required
def products():
    products = Product.query.order_by(Product.id.asc()).all()
    return render_template('admin/products.html', title='Manage Products', products=products)


@admin_bp.route('/products/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_product():
    form = ProductForm()

    form.category_id.choices = [(0, 'No Category')] + [
        (c.id, c.name) for c in Category.query.order_by(Category.name).all()
    ]

    if form.validate_on_submit():
        filename = None
        if form.image.data:
            file = form.image.data
            filename = secure_filename(file.filename)
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))

        product = Product(
            name=form.name.data,
            description=form.description.data,
            price=form.price.data,
            stock=form.stock.data,
            image=filename,
            is_active=form.is_active.data,
            category_id=form.category_id.data if form.category_id.data != 0 else None
        )
        db.session.add(product)
        db.session.commit()
        flash('Product added successfully!', 'success')
        return redirect(url_for('admin.products'))

    return render_template('admin/add_product.html', title='Add Product', form=form)


@admin_bp.route('/products/<int:product_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    form = ProductForm(obj=product)

    form.category_id.choices = [(0, 'No Category')] + [
        (c.id, c.name) for c in Category.query.order_by(Category.name).all()
    ]

    if form.validate_on_submit():
        if form.image.data:
            file = form.image.data
            filename = secure_filename(file.filename)
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            product.image = filename

        product.name = form.name.data
        product.description = form.description.data
        product.price = form.price.data
        product.stock = form.stock.data
        product.is_active = form.is_active.data
        product.category_id = form.category_id.data if form.category_id.data != 0 else None

        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('admin.products'))

    form.category_id.data = product.category_id if product.category_id else 0
    return render_template('admin/edit_product.html', title='Edit Product', form=form, product=product)


@admin_bp.route('/products/<int:product_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('admin.products'))


@admin_bp.route('/orders')
@login_required
@admin_required
def orders():
    orders = Order.query.order_by(Order.date_ordered.desc()).all()
    return render_template('admin/orders.html', title='Manage Orders', orders=orders)


@admin_bp.route('/orders/<int:order_id>/status', methods=['POST'])
@login_required
@admin_required
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status')
    if new_status in ['Pending', 'Shipped', 'Delivered', 'Cancelled']:
        order.status = new_status
        db.session.commit()
        flash(f'Order #{order.id} status updated to {new_status}.', 'success')
    return redirect(url_for('admin.orders'))


@admin_bp.route('/users')
@login_required
@admin_required
def users():
    users = User.query.order_by(User.id.asc()).all()
    return render_template('admin/users.html', title='Manage Users', users=users)


# ====================== BAN / LOCK ======================

@admin_bp.route('/user/<int:user_id>/ban', methods=['GET', 'POST'])
@login_required
@admin_required
def ban_user(user_id):
    user = User.query.get_or_404(user_id)

    if user.is_admin:
        flash('You cannot ban an admin.', 'danger')
        return redirect(url_for('admin.users'))

    if request.method == 'POST':
        ban_type = request.form.get('ban_type')
        ban_days = request.form.get('ban_days', type=int)
        ban_reason = request.form.get('ban_reason', '').strip()

        user.is_banned = True
        user.is_locked = False  # Cannot be locked and banned at the same time
        user.ban_reason = ban_reason if ban_reason else None

        if ban_type == 'temporary' and ban_days and ban_days > 0:
            user.banned_until = datetime.now(timezone.utc) + timedelta(days=ban_days)
        else:
            user.banned_until = None  # Permanent

        db.session.commit()
        flash(f'User {user.username} has been banned.', 'success')
        return redirect(url_for('admin.users'))

    return render_template('admin/ban_user.html', title='Ban User', user=user)


@admin_bp.route('/user/<int:user_id>/unban', methods=['POST'])
@login_required
@admin_required
def unban_user(user_id):
    user = User.query.get_or_404(user_id)

    if user.is_admin:
        flash('You cannot modify an admin.', 'danger')
        return redirect(url_for('admin.users'))

    user.is_banned = False
    user.banned_until = None
    user.ban_reason = None
    db.session.commit()

    flash(f'User {user.username} has been unbanned.', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/user/<int:user_id>/lock', methods=['POST'])
@login_required
@admin_required
def lock_user(user_id):
    user = User.query.get_or_404(user_id)

    if user.is_admin:
        flash('You cannot lock an admin.', 'danger')
        return redirect(url_for('admin.users'))

    if user.is_banned:
        flash('This user is banned. Unban them first before locking.', 'warning')
        return redirect(url_for('admin.users'))

    user.is_locked = not user.is_locked
    db.session.commit()

    status = 'locked' if user.is_locked else 'unlocked'
    flash(f'User {user.username} has been {status}.', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/user/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.is_admin:
        flash('You cannot delete an admin.', 'danger')
        return redirect(url_for('admin.users'))

    db.session.delete(user)
    db.session.commit()
    flash(f'User {user.username} has been deleted.', 'success')
    return redirect(url_for('admin.users'))