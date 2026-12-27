# Factory Stock Management System

A command-line application to manage factory stock supply, built with Python and MySQL.

## Features
- Add suppliers and items
- Record stock received (IN) and used (OUT)
- Prevents stock from going below zero
- Low stock alerts based on reorder level
- Transaction history

## Database
Three related tables: `suppliers`, `items` and `transactions`, linked with foreign keys.

## Setup
1. Install Python 3 and MySQL Server.
2. Install the connector: `pip install -r requirements.txt`
3. Create the database: run `schema.sql` in MySQL Workbench, or `mysql -u root -p < schema.sql`
4. Start the app: `python main.py`

<img width="1582" height="747" alt="image" src="https://github.com/user-attachments/assets/deb4031e-6775-40aa-a565-5ebb30b3f98f" />
