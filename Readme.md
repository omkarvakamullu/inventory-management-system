# Inventory Management System

A web-based Inventory Management System built using Python, Django, MySQL, and Django REST Framework. This application helps manage products, monitor stock levels, track inventory transactions, and maintain inventory records.

## Features

- **User Authentication:** User registration, login, and logout.
- **Product Management:** Add, view, edit, delete, and search products.
- **Stock Management:** Manage stock through Stock In and Stock Out operations.
- **Low Stock Alerts:** Identify products with low stock levels.
- **Dashboard & Summary:** View product count, total quantity, and inventory value.
- **Transaction History:** Track stock movements and the users responsible.
- **CSV Export:** Export inventory information.
- **REST API:** Perform product operations through API endpoints.
- **API Authentication:** Token-based authentication and JWT authentication.

## Technologies Used

- Python
- Django
- Django REST Framework
- MySQL
- HTML
- CSS
- JavaScript
- Git and GitHub

## Project Structure

```text
inventory_project/
│
├── inventory_project/
│   ├── settings.py
│   ├── urls.py
│   └── ...
│
├── products/
│   ├── migrations/
│   ├── templates/
│   ├── static/
│   ├── models.py
│   ├── views.py
│   ├── serializers.py
│   └── urls.py
│
├── manage.py
└── README.md
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/omkarvakamullu/inventory-management-system.git
```

2. Navigate to the project directory:

```bash
cd inventory-management-system
```

3. Install the required packages:

```bash
pip install django mysqlclient python-dotenv djangorestframework djangorestframework-simplejwt
```

4. Create a `.env` file in the same directory as `manage.py` and configure your environment variables:

```env
DJANGO_SECRET_KEY=your-secret-key
DB_NAME=inventory_db
DB_USER=your-database-user
DB_PASSWORD=your-database-password
```

5. Configure your MySQL database and ensure the database exists.

6. Apply database migrations:

```bash
python manage.py migrate
```

7. Create a superuser if required:

```bash
python manage.py createsuperuser
```

8. Start the development server:

```bash
python manage.py runserver
```

9. Open the application:

```text
http://127.0.0.1:8000/
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/products/` | List products |
| POST | `/api/products/` | Create a product |
| GET | `/api/products/<id>/` | Retrieve a product |
| PUT | `/api/products/<id>/` | Update a product |
| PATCH | `/api/products/<id>/` | Partially update a product |
| DELETE | `/api/products/<id>/` | Delete a product |

## Developer

**Omkar Vakamullu**

GitHub: [omkarvakamullu](https://github.com/omkarvakamullu)

---

*Developed as a hands-on project to strengthen Python, Django, database management, and REST API development skills.*