# Commercial Coms - E-commerce Platform

A full-featured e-commerce platform built with FastAPI, featuring user authentication, product management, shopping cart, favorites, and order processing.

## Features

- User registration and authentication
- Product management (CRUD operations)
- Category management
- Shopping cart functionality
- Favorites/wishlist
- Order processing
- Secure payment integration (Stripe)
- Admin panel for product and order management

## Tech Stack

- **Backend**: FastAPI
- **Database**: SQLite (default) / PostgreSQL
- **ORM**: SQLAlchemy
- **Authentication**: JWT
- **Payments**: Stripe
- **Deployment**: Uvicorn

## Installation

1. Clone the repository:
   ```
   git clone <repository-url>
   cd commercial-coms
   ```

2. Create a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Create a `.env` file based on `.env.example`:
   ```
   cp .env.example .env
   ```
   Update the values in `.env` as needed, especially the `SECRET_KEY`.

5. Run the application:
   ```
   uvicorn main:app --reload
   ```

## API Documentation

Once the server is running, you can access:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Project Structure

```
├── app/
│   ├── api/          # API routes
│   ├── core/         # Core configurations and utilities
│   ├── db/           # Database session
│   └── models/       # Database models
├── main.py           # Application entry point
├── requirements.txt  # Dependencies
└── .env.example      # Environment variables template
```

## Key Modules

### Authentication
- User registration and login
- JWT-based authentication
- Password hashing with bcrypt

### Products
- Create, read, update, delete products
- Category management
- Stock quantity tracking

### Shopping Cart
- Add/remove items
- Update quantities
- Stock validation

### Favorites
- Add/remove favorite products

### Orders
- Create orders from cart
- Order history
- Status tracking

### Admin Features
- Manage products and categories
- View all orders
- Update order statuses

## Environment Variables

Refer to `.env.example` for all required environment variables.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License.