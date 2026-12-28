import sqlite3

def verify_schema(file):
    # Set expected column names for each table
    database_columns = {"FOOD_UUID", "NAME", "CALORIES", "PROTEIN", "CARBS", "FAT", "SERVING_SIZE"}
    journal_columns = {"JOURNAL_UUID", "FOOD_UUID", "MEAL_TYPE", "PORTION", "DATE"}
    goal_columns = {"CALORIES", "PROTEIN", "CARBS", "FAT"}
    # Set expected table names
    tables = {
        "Food_Database": database_columns,
        "Food_Journal": journal_columns,
        "Goals": goal_columns 
        }

    print("Verifying the backup file's schema...")

    try: 
        # Establish connection to the passed tmp DB path
        conn = sqlite3.connect(file)
        cursor = conn.cursor()
        for table_name, expected_columns in tables.items():
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            existing_columns = {row[1] for row in columns}
            if not expected_columns.issubset(existing_columns):
                missing = expected_columns - existing_columns
                unexpected = existing_columns - expected_columns
                print(f"Schema mismatch detected.")
                if missing:
                    return f"Missing columns: {missing}"
                if unexpected:
                    return f"Unexpected columns found: {unexpected}"
            else:
                print(f"{table_name} schema verified successfully.")
        return True
    except sqlite3.Error as error:
        print("The following error occurred -", error)
        return False
    finally:
        cursor.close()
        conn.close()    
