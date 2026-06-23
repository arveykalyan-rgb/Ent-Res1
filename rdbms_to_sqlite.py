import sqlite3

SQL_INPUT_FILE = 'source_rdbms.sql'
DB_FILE = 'my_database.db'  # Change this to my_database.db

def run_rdbms_pipeline():
    print("Reading and executing RDBMS script files...")
    
    # Connect to SQLite
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()
    
    # 1. EXTRACT & LOAD STAGING: Run the external SQL script to make the raw relational tables
    with open(SQL_INPUT_FILE, 'r') as file:
        sql_script = file.read()
    cursor.executescript(sql_script)
    
    # 2. TRANSFORM: Link (JOIN) clients and companies together into a flat table layout
    print("Joining relational tables together for Entity Resolution matching...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS RDBMS (
            client_id INTEGER PRIMARY KEY,
            name TEXT,
            email TEXT,
            phone TEXT,
            company TEXT,
            city TEXT
        )
    ''')
    
    # Use a LEFT JOIN to link clients to their relative company records using company_id keys
    cursor.execute('''
        INSERT OR REPLACE INTO RDBMS (client_id, name, email, phone, company, city)
        SELECT 
            c.client_id,
            c.full_name,
            c.email_address,
            c.phone_number,
            co.company_name,
            co.city
        FROM staging_clients c
        LEFT JOIN staging_companies co ON c.company_id = co.company_id
    ''')
    
    # Clean up the staging tables to keep our workspace neat
    cursor.execute("DROP TABLE IF EXISTS staging_clients")
    cursor.execute("DROP TABLE IF EXISTS staging_companies")
    
    connection.commit()
    connection.close()
    print("RDBMS data completely merged and loaded into SQLite target database!")

if __name__ == "__main__":
    run_rdbms_pipeline()