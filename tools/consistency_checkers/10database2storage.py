from roback.database.database import get_db
from sqlalchemy import text

def main():
    db = next(get_db())
    rowsfromdatabase = db.execute(text('SELECT filename, primary_url FROM storageobject_table'))

    for row in rowsfromdatabase:
        filename, primary_url = row[0], row[1]
        print(f"Filename: {filename}, Primary URL: {primary_url}")


if __name__ == "__main__":
    main() 
