import csv
import sqlite3

CSV_FILE = 'source_data.csv'
DB_FILE = 'my_database.db'  # Change this to my_database.db

def run_csv_pipeline():
    print("Extracting records from the Flat File (CSV)...")
    
    # 1. EXTRACT: Read data from the CSV file
    extracted_rows = []
    with open(CSV_FILE, mode='r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            extracted_rows.append(row)
            
    # 2. TRANSFORM: Standardize keys to match our database structure
    transformed_rows = []
    for row in extracted_rows:
        record_id = row.get('id')
        name = row.get('name', '').strip()
        email = row.get('email', '').strip()
        phone = row.get('phone', '').strip()
        company = row.get('company', '').strip()
        city = row.get('location', '').strip() # mapping 'location' column to 'city'
        
        transformed_rows.append((record_id, name, email, phone, company, city))
        
    print(f"Processed {len(transformed_rows)} CSV. Loading into SQLite...")

    # 3. LOAD: Save data to a dedicated flat file table in SQLite
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS CSV (
            csv_id TEXT PRIMARY KEY,
            name TEXT,
            email TEXT,
            phone TEXT,
            company TEXT,
            city TEXT
        )
    ''')
    
    cursor.executemany('''
        INSERT OR REPLACE INTO CSV (csv_id, name, email, phone, company, city)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', transformed_rows)
    
    connection.commit()
    connection.close()
    print("Flat file data successfully loaded into SQLite!")

if __name__ == "__main__":
    run_csv_pipeline()