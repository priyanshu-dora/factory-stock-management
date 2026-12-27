# Factory Stock Management System

A command-line application to manage factory stock supply, built with Python and MySQL.

## Features
- Add suppliers and items
- Record stock received (IN) and used (OUT)
- Prevents stock from going below zero
- Low stock alerts based on reorder level
- Transaction history
- Search items by name (partial match)

## Database
Three related tables: `suppliers`, `items` and `transactions`, linked with foreign keys.

## Setup
1. Install Python 3 and MySQL Server.
2. Install the connector: `pip install -r requirements.txt`
3. Create the database: run `schema.sql` in MySQL Workbench, or `mysql -u root -p < schema.sql`
4. Start the app: `python main.py`


## Demo
![Low stock alert](demo.png)
