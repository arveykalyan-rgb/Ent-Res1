import sqlite3
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

def get_table_details(db_path):
    """Finds the table name and its columns."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
        res = cursor.fetchone()
        table_name = res[0] if res else None
        if not table_name:
            return None, []
        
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
    return columns[0] if columns else None

def resolve_entities():
    # 1. Discover table names and their columns
    csv_table, csv_cols = get_table_details("CSV.db")
    dbms_table, dbms_cols = get_table_details("DBMS.db")
    rdbms_table, rdbms_cols = get_table_details("RDBMS.db")

    if not (csv_table and dbms_table and rdbms_table):
        print("Error: Missing database files or internal tables.")
        return

    id_opts = ['id', 'doc_id', 'user_id', 'primary_key', 'uid']
    name_opts = ['name', 'entity_name', 'username', 'full_name', 'customer_name']
    email_opts = ['email', 'email_address', 'mail']

    csv_select = f"SELECT {map_column(csv_cols, id_opts)} AS doc_id, {map_column(csv_cols, name_opts)} AS name, {map_column(csv_cols, email_opts)} AS email, {'company' if 'company' in csv_cols or 'company_name' in csv_cols else 'NULL'} AS company, 'csv' AS source FROM csv_db.{csv_table}"
    dbms_select = f"SELECT {map_column(dbms_cols, id_opts)} AS doc_id, {map_column(dbms_cols, name_opts)} AS name, {map_column(dbms_cols, email_opts)} AS email, {'company' if 'company' in dbms_cols or 'company_name' in dbms_cols else 'NULL'} AS company, 'dbms' AS source FROM dbms_db.{dbms_table}"
    rdbms_select = f"SELECT {map_column(rdbms_cols, id_opts)} AS doc_id, {map_column(rdbms_cols, name_opts)} AS name, {map_column(rdbms_cols, email_opts)} AS email, {'company' if 'company' in rdbms_cols or 'company_name' in rdbms_cols else 'NULL'} AS company, 'rdbms' AS source FROM rdbms_db.{rdbms_table}"

    # 2. Connect to database session and pull data
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute("ATTACH DATABASE 'CSV.db' AS csv_db;")
    cursor.execute("ATTACH DATABASE 'DBMS.db' AS dbms_db;")
    cursor.execute("ATTACH DATABASE 'RDBMS.db' AS rdbms_db;")

    unified_query = f"CREATE TEMP TABLE unified_records AS {csv_select} UNION ALL {dbms_select} UNION ALL {rdbms_select};"
    cursor.execute(unified_query)

    match_query = """
        SELECT 
            a.name AS [Entity1 Name],
            a.doc_id AS [Doc_id 1],
            a.source AS [Source 1],
            b.name AS [Entity2 Name],
            b.doc_id AS [Doc_id 2],
            b.source AS [Source 2],
            CASE 
                WHEN a.email = b.email AND a.email IS NOT NULL AND a.email != '' THEN 'Exact Email Match'
                ELSE 'Fuzzy Match'
            END AS [Match Reason],
            CASE 
                WHEN a.email = b.email AND a.email IS NOT NULL AND a.email != '' THEN a.email
                ELSE a.name || ' | ' || COALESCE(a.company, 'No Company')
            END AS [Match_Doc]
        FROM unified_records a
        JOIN unified_records b ON (a.source != b.source OR a.doc_id < b.doc_id)
        WHERE (a.email = b.email AND a.email IS NOT NULL AND a.email != '')
    """
    
    # 3. Load results into a pandas DataFrame instead of a raw text format
    df = pd.read_sql_query(match_query, conn)
    conn.close()

    # 4. Generate & format the Excel File
    output_filename = "Entity_Resolution_Results.xlsx"
    
    with pd.ExcelWriter(output_filename, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Resolved Entities', index=False)
        
        # Access openpyxl objects for aesthetic styling
        workbook  = writer.book
        worksheet = writer.sheets['Resolved Entities']
        
        # Define visual styles (Classic Dark Blue Header + light gray cell gridlines)
        header_font = Font(name='Segoe UI', size=11, bold=True, color='FFFFFF')
        header_fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid')
        data_font = Font(name='Segoe UI', size=10)
        thin_border = Border(
            left=Side(style='thin', color='D9D9D9'),
            right=Side(style='thin', color='D9D9D9'),
            top=Side(style='thin', color='D9D9D9'),
            bottom=Side(style='thin', color='D9D9D9')
        )
        
        # Apply style to Header row
        for col_idx in range(1, len(df.columns) + 1):
            cell = worksheet.cell(row=1, column=col_idx)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center', vertical='center')

        # Apply formatting style to data rows and auto-adjust column sizes dynamically
        for row in worksheet.iter_rows(min_row=2, max_row=worksheet.max_row, min_col=1, max_col=worksheet.max_column):
            for cell in row:
                cell.font = data_font
                cell.border = thin_border
                # Align text columns left, document IDs center
                if cell.column in [1, 2, 3]:  # Replace [1, 2, 3] with the correct columns
                    cell.alignment = Alignment(horizontal='center')
                else:
                    cell.alignment = Alignment(horizontal='left')

        # Dynamically set width based on lengths of cell text strings
        for col in worksheet.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = get_column_letter(col[0].column)
            worksheet.column_dimensions[col_letter].width = max(max_len + 4, 12)

    print(f"✔ Success! Formatted spreadsheet saved as: '{output_filename}'")

if __name__ == "__main__":
    resolve_entities()
