import psycopg2

# Test connection to PostgreSQL
conn = psycopg2.connect(
    host="localhost",
    user="postgres",  # Use your username if different
    password="8660867435",  # Replace with your password
    dbname="postgres"  # Default database for testing
)
print("Connected to PostgreSQL!")
conn.close()
