# JSON to MySQL Data Loader

A Python application that fetches JSON data from a remote API and stores it in a MySQL database.

## Prerequisites

- Python 3.8 or higher
- MySQL 5.7+ or MariaDB 10.3+
- pip (Python package manager)

## Installation

1. **Create and activate virtual environment:**
   ```
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   
   # Windows
   python -m venv venv
   venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

3. **Create MySQL database:**
   ```
   CREATE DATABASE testdb CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

## Configuration


1. **Edit `.env` with your database credentials:**
   ```
   DB_HOST=localhost
   DB_PORT=3306
   DB_NAME=testdb
   DB_USER=root
   DB_PASSWORD=<password>
   ```
