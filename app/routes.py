from flask import render_template, redirect, url_for, flash, request, session, current_app
from flask_login import login_user, logout_user, current_user, login_required
from app import db
from app.models import User, Product, Category, Order, OrderItem
from app.forms import RegistrationForm, LoginForm
from flask import current_app as app

app = current_app._get_current_object()


# ====================== AUTH ======================

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html', title='Register', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.is_admin:
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('home'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()

        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password', 'danger')
            return redirect(url_for('login'))

        # Check if account is locked
        if user.is_locked:
            return redirect(url_for('account_locked'))

        # Check if account is banned
        if user.is_banned:
            return redirect(url_for('account_banned', user_id=user.id))

        login_user(user, remember=form.remember_me.data)

        if user.is_admin:
            flash(f'Welcome Admin, {user.username}!', 'success')
            return redirect(url_for('admin.dashboard'))

        flash(f'Welcome, {user.username}!', 'success')
        return redirect(url_for('home'))

    return render_template('login.html', title='Login', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))


# ====================== PUBLIC PAGES ======================

@app.route('/')
def home():
    products = Product.query.filter_by(is_active=True).order_by(Product.date_added.desc()).limit(8).all()
    categories = Category.query.all()
    return render_template('home.html', title='Home', products=products, categories=categories)


@app.route('/products')
def products():
    search = request.args.get('search', '')
    category_id = request.args.get('category', type=int)

    query = Product.query.filter_by(is_active=True)

    if search:
        query = query.filter(Product.name.ilike(f'%{search}%'))

    if category_id:
        query = query.filter_by(category_id=category_id)

    products = query.order_by(Product.date_added.desc()).all()
    categories = Category.query.all()

    return render_template('products.html', title='Products', products=products, categories=categories)


@app.route('/product/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    return render_template('product_detail.html', title=product.name, product=product)


# ====================== CART ======================

@app.route('/cart')
def cart():
    cart = session.get('cart', {})
    cart_items = []
    total = 0

    for product_id, quantity in cart.items():
        product = Product.query.get(int(product_id))
        if product:
            subtotal = product.price * quantity
            total += subtotal
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal
            })

    return render_template('cart.html', title='My Cart', cart_items=cart_items, total=total)


@app.route('/add-to-cart/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)

    if product.stock <= 0:
        flash('This product is out of stock.', 'warning')
        return redirect(url_for('product_detail', product_id=product_id))

    cart = session.get('cart', {})
    product_id_str = str(product_id)

    if product_id_str in cart:
        cart[product_id_str] += 1
    else:
        cart[product_id_str] = 1

    session['cart'] = cart
    flash(f'"{product.name}" added to cart!', 'success')
    return redirect(url_for('product_detail', product_id=product_id))


@app.route('/cart/update/<int:product_id>', methods=['POST'])
def update_cart(product_id):
    quantity = request.form.get('quantity', type=int)
    cart = session.get('cart', {})
    product_id_str = str(product_id)

    if quantity and quantity > 0:
        cart[product_id_str] = quantity
    else:
        cart.pop(product_id_str, None)

    session['cart'] = cart
    flash('Cart updated.', 'success')
    return redirect(url_for('cart'))


@app.route('/cart/remove/<int:product_id>', methods=['POST'])
def remove_from_cart(product_id):
    cart = session.get('cart', {})
    cart.pop(str(product_id), None)
    session['cart'] = cart
    flash('Item removed from cart.', 'info')
    return redirect(url_for('cart'))


# ====================== CHECKOUT ======================

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart = session.get('cart', {})
    if not cart:
        flash('Your cart is empty.', 'warning')
        return redirect(url_for('cart'))

    cart_items = []
    total = 0

    for product_id, quantity in cart.items():
        product = Product.query.get(int(product_id))
        if product:
            subtotal = product.price * quantity
            total += subtotal
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal
            })

    if request.method == 'POST':
        # Create Order
        order = Order(
            user_id=current_user.id,
            total_amount=total,
            status='Pending'
        )
        db.session.add(order)
        db.session.flush()  # get order.id

        # Create Order Items + reduce stock
        for item in cart_items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=item['product'].id,
                quantity=item['quantity'],
                price=item['product'].price
            )
            db.session.add(order_item)

            # Reduce stock
            item['product'].stock -= item['quantity']

        db.session.commit()

        # Clear cart
        session.pop('cart', None)

        flash('Order placed successfully!', 'success')
        return redirect(url_for('order_success', order_id=order.id))

    return render_template('checkout.html', title='Checkout', cart_items=cart_items, total=total)


@app.route('/order-success/<int:order_id>')
@login_required
def order_success(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('home'))
    return render_template('order_success.html', title='Order Successful', order=order)
@app.route('/my-orders')
@login_required
def my_orders():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.date_ordered.desc()).all()
    return render_template('my_orders.html', title='My Orders', orders=orders)
@app.route('/account-locked')
def account_locked():
    return render_template('account_locked.html', title='Account Locked')


@app.route('/account-banned/<int:user_id>')
def account_banned(user_id):
    user = User.query.get_or_404(user_id)
    return render_template('account_banned.html', title='Account Banned', user=user)