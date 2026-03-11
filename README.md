# Ansh Traders - Construction Materials E-commerce

A complete Django-based e-commerce website for selling construction materials including Cement, Loha (Iron), Sariya (Steel Bars), Reta (Sand), and Gitti (Gravel).

## Features

### Product Management
- **Categories**: Cement, Loha, Sariya, Reta, Gitti
- **Unit Types**:
  - Cement: Sold in bags
  - Loha & Sariya: Sold in kg
  - Reta & Gitti: Sold in trolley/truck
- **Minimum Order Quantities**: Bulk order validation
- **Stock Management**: Real-time inventory tracking

### Shopping Cart
- Add/Remove/Update quantities
- Bulk order validation (enforces minimum quantities)
- Stock availability checks

### Checkout & Delivery
- Location-based delivery charges
- Delivery areas: Local city, Nearby, Far areas
- COD (Cash on Delivery) support
- Razorpay online payment integration

### Order Management
- Order tracking (Pending → Confirmed → Shipped → Delivered)
- Order cancellation (before shipping)
- Payment status tracking

### User Features
- User registration & login
- Profile management
- Order history

### Admin Features
- Product management (add, edit, delete)
- Category management
- Order management with status updates
- Delivery location management
- Stock management

## Tech Stack

- **Backend**: Python, Django, Django REST Framework
- **Frontend**: HTML, CSS, Bootstrap 5, JavaScript
- **Database**: SQLite (development), PostgreSQL (production)
- **Payment Gateway**: Razorpay
- **Template**: Adapted from Kaira Bootstrap 5 Template

## Project Structure

```
construction_store/
├── construction_store/     # Project settings
├── users/                  # User authentication
├── products/               # Product catalog
├── cart/                   # Shopping cart
├── orders/                 # Order management
├── delivery/               # Delivery locations
├── payments/               # Payment processing
├── templates/              # HTML templates
├── static/                 # Static files (CSS, JS, images)
├── media/                  # Uploaded images
└── manage.py              # Django management script
```

## Installation

### 1. Clone the Repository
```bash
cd construction_store
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Superuser
```bash
python manage.py createsuperuser
```

### 6. Run Development Server
```bash
python manage.py runserver
```

Visit http://127.0.0.1:8000/ to view the site.

Admin panel: http://127.0.0.1:8000/admin/

## Configuration

### Razorpay Payment Setup
1. Create a Razorpay account at https://razorpay.com
2. Get your API keys from the dashboard
3. Update settings.py:
```python
RAZORPAY_KEY_ID = 'your_key_id'
RAZORPAY_KEY_SECRET = 'your_key_secret'
```

Or set environment variables:
```bash
export RAZORPAY_KEY_ID='your_key_id'
export RAZORPAY_KEY_SECRET='your_key_secret'
```

### Database (Production)
For PostgreSQL, update settings.py:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'construction_store',
        'USER': 'your_username',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## Usage

### Admin Panel
1. Login at `/admin/`
2. Add categories (Cement, Loha, Sariya, Reta, Gitti)
3. Add products with appropriate unit types
4. Add delivery locations with charges
5. Manage orders and update statuses

### Customer Flow
1. Browse products by category
2. Add to cart (respects minimum quantities)
3. Checkout with delivery information
4. Pay via COD or Razorpay
5. Track order status

### API Endpoints
- `/api/products/` - List all products
- `/api/categories/` - List all categories
- `/api/cart/` - View cart (authenticated)
- `/api/orders/` - View orders (authenticated)

## Delivery Charges Example

| Area Type | Charge |
|-----------|--------|
| Local City | ₹100 |
| Nearby (10-20km) | ₹200 |
| Far Area (20km+) | ₹500 |

## Minimum Order Quantities

| Product | Min Quantity | Unit |
|---------|-------------|------|
| Cement | 10 | bags |
| Sariya | 50 | kg |
| Loha | 50 | kg |
| Reta | 1 | trolley |
| Gitti | 1 | trolley |

## Security Features

- CSRF protection
- SQL injection protection (Django ORM)
- XSS protection
- Password hashing
- Session security

## License

This project is open source and available for commercial use.

## Support

For support, contact: info@anshtraders.com

## Future Enhancements

- [ ] GST billing
- [ ] Invoice PDF generation
- [ ] WhatsApp order notifications
- [ ] Dealer login system
- [ ] Advanced inventory tracking
- [ ] Multi-vendor support

---

**Built with ❤️ for Construction Businesses**
