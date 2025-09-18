#!/usr/bin/env python3
import sqlite3
import os

def run_schema():
    # Read the schema file
    with open('schema.sql', 'r') as f:
        schema_sql = f.read()
    
    # Connect to SQLite database (creates it if it doesn't exist)
    conn = sqlite3.connect('college_predictor.db')
    cursor = conn.cursor()
    
    try:
        # Execute the schema
        cursor.executescript(schema_sql)
        conn.commit()
        print("✅ Database schema executed successfully!")
        
        # Verify the tables were created
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"📊 Created tables: {[table[0] for table in tables]}")
        
        # Check if data was inserted
        cursor.execute("SELECT COUNT(*) FROM colleges;")
        college_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM cutoffs;")
        cutoff_count = cursor.fetchone()[0]
        
        print(f"📈 Inserted {college_count} colleges and {cutoff_count} cutoff records")
        
    except Exception as e:
        print(f"❌ Error executing schema: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    run_schema()
