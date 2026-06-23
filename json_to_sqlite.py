import json
import sqlite3

JSON_FILE = 'source_dbms.json'
DB_FILE = 'my_database.db'  # Change this to my_database.db

def run_json_pipeline():
    print("Extracting records from JSON DBMS file...")
    
    # 1. EXTRACT: Load the JSON data
    with open(JSON_FILE, 'r') as file:
        raw_records = json.load(file)
        
    transformed_records = []
    
    # 2. TRANSFORM: Unpack the nested properties safely
    for record in raw_records:
        doc_id = record.get('_id')
        name = record.get('customer_name', '').strip()
        
        # Grab properties out of the nested 'contact' block safely if it exists
        contact = record.get('contact', {})
        email = contact.get('email', '').strip()
        phone = contact.get('phone', '').strip()
        
        # Grab properties out of the nested 'employment' block safely if it exists
        employment = record.get('employment', {})
        company = employment.get('company', '').strip()
        city = employment.get('city', '').strip()
        
        # Pack them into a standard row structure
        transformed_records.append((doc_id, name, email, phone, company, city))

    print(f"Successfully processed {len(transformed_records)} records. Loading into SQLite...")

    # 3. LOAD: Save data to SQLite
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()
    
    # Generate the table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS DBMS (
            doc_id TEXT PRIMARY KEY,
            name TEXT,
            email TEXT,
            phone TEXT,
            company TEXT,
            city TEXT
        )
    ''')
    
    # Save rows into our database table
    cursor.executemany('''
        INSERT OR REPLACE INTO DBMS (doc_id, name, email, phone, company, city)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', transformed_records)
    
    connection.commit()
    connection.close()
    print("Database update successful!")

if __name__ == "__main__":
    run_json_pipeline()