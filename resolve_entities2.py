import sqlite3
from tabulate import tabulate

def get_table_details(db_path):
    """Finds the table name and its columns."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get table name
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
        table_name = cursor.fetchone()
        if not table_name:
            return None, []
        table_name = table_name[0]
        
        # Get column names
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = [col[1].lower() for col in cursor.fetchall()]
        
        conn.close()
        return table_name, columns
    except Exception as e:
        print(f"Error reading {db_path}: {e}")
        return None, []

def map_column(columns, possibilities):
    """Finds which column name exists in the table from a list of possibilities."""
    for p in possibilities:
        if p in columns:
            return p
    # Fallback to the first column if no match is found
    return columns[0] if columns else None

def resolve_entities():
    # 1. Discover table names and their columns
    csv_table, csv_cols = get_table_details("CSV.db")
    dbms_table, dbms_cols = get_table_details("DBMS.db")
    rdbms_table, rdbms_cols = get_table_details("RDBMS.db")

    if not (csv_table and dbms_table and rdbms_table):
        print("Missing one or more database files!")
        return

    # 2. Map columns dynamically based on typical naming conventions
    # This ensures it works even if one uses 'id' and another uses 'user_id'
    id_opts = ['id', 'doc_id', 'user_id', 'primary_key', 'uid']
    name_opts = ['name', 'entity_name', 'username', 'full_name', 'customer_name']
    email_opts = ['email', 'email_address', 'mail']
    comp_opts = ['company', 'company_name', 'organization', 'org']

    # Build the dynamic SELECT segments
    csv_select = f"SELECT {map_column(csv_cols, id_opts)} AS doc_id, {map_column(csv_cols, name_opts)} AS name, {map_column(csv_cols, email_opts)} AS email, {'company' if 'company' in csv_cols or 'company_name' in csv_cols else 'NULL'} AS company, 'csv' AS source FROM csv_db.{csv_table}"
    dbms_select = f"SELECT {map_column(dbms_cols, id_opts)} AS doc_id, {map_column(dbms_cols, name_opts)} AS name, {map_column(dbms_cols, email_opts)} AS email, {'company' if 'company' in dbms_cols or 'company_name' in dbms_cols else 'NULL'} AS company, 'dbms' AS source FROM dbms_db.{dbms_table}"
    rdbms_select = f"SELECT {map_column(rdbms_cols, id_opts)} AS doc_id, {map_column(rdbms_cols, name_opts)} AS name, {map_column(rdbms_cols, email_opts)} AS email, {'company' if 'company' in rdbms_cols or 'company_name' in rdbms_cols else 'NULL'} AS company, 'rdbms' AS source FROM rdbms_db.{rdbms_table}"

    # 3. Connect to coordinator session and attach files
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute("ATTACH DATABASE 'CSV.db' AS csv_db;")
    cursor.execute("ATTACH DATABASE 'DBMS.db' AS dbms_db;")
    cursor.execute("ATTACH DATABASE 'RDBMS.db' AS rdbms_db;")

    # 4. Construct unified query dynamically
    unified_query = f"""
        CREATE TEMP TABLE unified_records AS
        {csv_select}
        UNION ALL
        {dbms_select}
        UNION ALL
        {rdbms_select};
    """
    cursor.execute(unified_query)

    # 5. Execute matching logic
    match_query = """
        SELECT 
            a.name AS Entity1_Name,
            a.doc_id AS Doc_id_1,
            a.source AS Source_1,
            b.name AS Entity2_Name,
            b.doc_id AS Doc_id_2,
            b.source AS Source_2,
            CASE 
                WHEN a.email = b.email AND a.email IS NOT NULL AND a.email != '' THEN 'Exact Email Match'
                ELSE 'Fuzzy Match'
            END AS Match_Reason,
            CASE 
                WHEN a.email = b.email AND a.email IS NOT NULL AND a.email != '' THEN a.email
                ELSE a.name || ' | ' || COALESCE(a.company, 'No Company')
            END AS Match_Doc
        FROM unified_records a
        JOIN unified_records b 
          ON (a.source != b.source OR a.doc_id < b.doc_id)
        WHERE 
            (a.email = b.email AND a.email IS NOT NULL AND a.email != '')
    """
    
    cursor.execute(match_query)
    final_results = cursor.fetchall()

    # 6. Format and display tabular output layout
    headers = [
        "Entity1 Name", "Doc_id", "Source 1", 
        "Entity2 Name", "Doc_id", "Source 2", 
        "Match Reason", "Match_Doc"
    ]

    print("=" * 140)
    print(f"{'ENTITY RESOLUTION RESULTS':^140}")
    print("=" * 140)
    print(tabulate(final_results, headers=headers, tablefmt="grid"))
    
    conn.close()

if __name__ == "__main__":
    resolve_entities()
