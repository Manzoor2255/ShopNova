# 🛒 ShopNova

**Shop the Future** — A modern full-stack e-commerce web application built with Flask.

ShopNova is a complete online shopping platform with separate experiences for customers and administrators.

<br>

## ✨ Features

### Customer Features
- 🔐 User Registration & Login
- 🛍️ Browse and search products
- 📦 Product detail pages
- 🛒 Shopping Cart (add, update, remove items)
- ✅ Checkout & Place Orders
- 📋 View Order History (My Orders)
- 🌙 Dark Mode support

### Admin Features
- 📊 Admin Dashboard with statistics
- ➕ Add / Edit / Delete Products
- 🖼️ Product image uploads
- 📦 Manage Orders (update status: Pending → Shipped → Delivered → Cancelled)
- 👥 Manage Users
  - Ban / Unban users
  - Lock / Unlock accounts
  - Delete users
- 🔒 Completely separate Admin Panel UI

<br>

## 🛠️ Tech Stack

| Category       | Technology                  |
|----------------|-----------------------------|
| Backend        | Python, Flask               |
| Database       | MySQL + SQLAlchemy          |
| Authentication | Flask-Login                 |
| Forms          | Flask-WTF                   |
| Frontend       | Bootstrap 5 + Custom CSS    |
| Environment    | python-dotenv               |

<br>

## 📁 Project Structure

```
ShopNova/
├── app/
│   ├── admin/
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css
│   │   ├── images/
│   │   │   └── logo.png
│   │   └── uploads/
│   │       └── products/
│   ├── templates/
│   │   ├── admin/
│   │   │   ├── base_admin.html
│   │   │   ├── dashboard.html
│   │   │   ├── products.html
│   │   │   ├── add_product.html
│   │   │   ├── edit_product.html
│   │   │   ├── orders.html
│   │   │   └── users.html
│   │   ├── base.html
│   │   ├── home.html
│   │   ├── products.html
│   │   ├── product_detail.html
│   │   ├── cart.html
│   │   ├── checkout.html
│   │   ├── order_success.html
│   │   ├── my_orders.html
│   │   ├── login.html
│   │   └── register.html
│   ├── __init__.py
│   ├── models.py
│   ├── forms.py
│   └── routes.py
├── .env
├── .gitignore
├── config.py
├── run.py
├── requirements.txt
└── README.md
```

<br>

## 🚀 Installation

### 1. Clone the repository
```bash
git clone https://github.com/Manzoor2255/ShopNova.git
cd ShopNova
```

### 2. Create and activate virtual environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

Create a `.env` file in the root directory:

```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=mysql+pymysql://username:password@localhost/shopnova_db
```

> **Note:** If your MySQL password contains `@`, replace it with `%40`  
> Example: `root@123` → `root%40123`

### 5. Create the database

In MySQL Workbench or MySQL CLI:

```sql
CREATE DATABASE shopnova_db;
```

### 6. Run the application
```bash
python run.py
```

Open your browser and go to:  
**http://127.0.0.1:5000**

<br>

## 🔑 Default Admin Account

After first run, create an admin user using the Flask shell:

```python
from app import create_app, db
from app.models import User

app = create_app()
with app.app_context():
    admin = User(username='admin', email='admin@shopnova.com', is_admin=True)
    admin.set_password('admin123')
    db.session.add(admin)
    db.session.commit()
    print("Admin created!")
```

**Login credentials:**
- Username: `admin`
- Password: `admin123`

<br>

## 📸 Screenshots

> Add your screenshots in a `screenshots/` folder later.

<br>

## 🗺️ Future Improvements

- [ ] Product Categories management
- [ ] Product reviews & ratings
- [ ] Wishlist
- [ ] Payment gateway integration
- [ ] Email notifications
- [ ] Better product image gallery
- [ ] Pagination
- [ ] Order detail page

<br>

## 📄 License

This project is open source and available under the MIT License.

<br>

---

**Built with ❤️ using Flask**  
**ShopNova — Shop the Future**
