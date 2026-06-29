import sqlite3
from difflib import SequenceMatcher
from tqdm import tqdm

DB_FILE = 'my_database.db'

def get_similarity(str1, str2):
    """Calculates how close two pieces of text are (0.0 to 1.0)."""
    if not str1 or not str2:
        return 0.0
    return SequenceMatcher(None, str1.lower().strip(), str2.lower().strip()).ratio()

def run_entity_resolution():
    print("Connecting to central database...")
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()

    # 1. Gather data from all three tables we created updated
    cursor.execute("SELECT name, email, phone, company, 'dbms' FROM DBMS")
    dbms_data = cursor.fetchall()

    cursor.execute("SELECT name, email, phone, company, 'rdbms' FROM RDBMS")
    rdbms_data = cursor.fetchall()

    cursor.execute("SELECT name, email, phone, company, 'flat_file' FROM CSV")
    flat_data = cursor.fetchall()

    # Combine everything into one giant pool to check
    all_records = dbms_data + rdbms_data + flat_data
    print(f"Total records gathered across all sources: {len(all_records)}")

    # 2. Compare every record to every other record (Deduplication loop)
    resolved_pairs = []
    checked = set() # Keeps us from checking the same pair twice

    print("Analyzing records for matching entities...")
    for i, rec1 in enumerate(tqdm(all_records)):
        for j, rec2 in enumerate(all_records):
            if i >= j: 
                continue # Skip comparing a record to itself or repeating a check
                
            name1, email1, phone1, comp1, src1 = rec1
            name2, email2, phone2, comp2, src2 = rec2

            # RULE A: Strong Match (Identical Email)
            if email1 and email2 and (email1.lower().strip() == email2.lower().strip()):
                resolved_pairs.append((name1, src1, name2, src2, "Exact Email Match"))
                continue

            # RULE B: Fuzzy Match (Similar Name + Same Company or Location)
            name_score = get_similarity(name1, name2)
            comp_score = get_similarity(comp1, comp2)

            # If names are 80%+ similar AND companies are 80%+ similar
            if name_score >= 0.80 and comp_score >= 0.80:
                resolved_pairs.append((name1, src1, name2, src2, f"Fuzzy Match ({int(name_score*100)}%)"))

    # 3. Print out the discovered duplicates in a clean tabular manner!
    print("\n" + "=" * 115)
    print(f"{'ENTITY RESOLUTION RESULTS':^115}")
    print("=" * 115)
    
    if not resolved_pairs:
        print(f"{'No duplicate entities found.':^115}")
    else:
        # Define table headers and their column widths
        # '-' sign left-aligns the text within the allotted padding width
        header_format = "| {:<25} | {:<12} | {:<25} | {:<12} | {:<25} |"
        row_format = "| {:<25} | {:<12} | {:<25} | {:<12} | {:<25} |"
        
        # Print Table Headers
        print(header_format.format("Entity 1 Name", "Source 1", "Entity 2 Name", "Source 2", "Match Reason"))
        print("-" * 115)
        
        # Print Table Rows
        for match in resolved_pairs:
            # Truncate strings longer than column width to prevent layout breaking
            n1 = (match[0][:22] + '...') if len(match[0]) > 25 else match[0]
            s1 = match[1]
            n2 = (match[2][:22] + '...') if len(match[2]) > 25 else match[2]
            s2 = match[3]
            reason = match[4]
            
            print(row_format.format(n1, s1, n2, s2, reason))
            
    print("=" * 115)
    connection.close()

if __name__ == "__main__":
    run_entity_resolution()
