import sqlite3
import requests
import csv
from datetime import datetime

DB_NAME = "quotes.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quote TEXT NOT NULL,
            author TEXT NOT NULL,
            saved_at TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def fetch_and_save():
    response = requests.get("https://dummyjson.com/quotes/random")
    if response.status_code == 200:
        data = response.json()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO quotes (quote, author, saved_at) VALUES (?, ?, ?)",
                       (data["quote"], data["author"], now))
        conn.commit()
        conn.close()
        print(f'\n[SUCCESS] Saved: "{data["quote"]}" - {data["author"]}')
    else:
        print("\n[ERROR] Failed to fetch quote.")

def search_quotes():
    term = input("\nEnter search keyword/author: ").strip()
    if not term:
        return
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, quote, author, saved_at FROM quotes WHERE quote LIKE ? OR author LIKE ?", 
                   (f"%{term}%", f"%{term}%"))
    results = cursor.fetchall()
    conn.close()

    print(f"\n--- Matches Found ({len(results)}) ---")
    for r in results:
        print(f"[{r[0]}] \"{r[1]}\" - {r[2]} ({r[3]})")

def export_csv():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, quote, author, saved_at FROM quotes")
    rows = cursor.fetchall()
    conn.close()

    with open("quotes_export.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Quote", "Author", "Saved At"])
        writer.writerows(rows)
    print(f"\n[SUCCESS] Exported {len(rows)} records to quotes_export.csv")

def menu():
    init_db()
    while True:
        print("\n=================================")
        print("    QUOTE MANAGER CLI DASHBOARD   ")
        print("=================================")
        print("1. Fetch & Save New Quote")
        print("2. Search Saved Quotes")
        print("3. Export Records to CSV")
        print("4. Exit")
        choice = input("Select an option (1-4): ").strip()

        if choice == "1":
            fetch_and_save()
        elif choice == "2":
            search_quotes()
        elif choice == "3":
            export_csv()
        elif choice == "4":
            print("\nGoodbye!")
            break
        else:
            print("\nInvalid option. Try again.")

if __name__ == "__main__":
    menu()
