import os
import sqlite3


def calculate_database_stats(dir: str, name: str):
    conn = sqlite3.connect(os.path.join(dir, f"{name}/{name}.sqlite"))
    cursor = conn.cursor()

    result = {"tables": {}}

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()

    for (table_name,) in tables:
        cursor.execute(f'PRAGMA table_info("{table_name}");')
        columns_info = cursor.fetchall()

        columns = []
        for col in columns_info:
            col_dict = {
                "name": col[1],
                "type": col[2],
                "primary_key": bool(col[5])
            }
            columns.append(col_dict)

        cursor.execute(f'SELECT COUNT(*) FROM "{table_name}";')
        row_count = cursor.fetchone()[0]

        result["tables"][table_name] = {
            "columns": columns,
            "row_count": row_count   
        }

    result["Total Tables"] = len(result["tables"])
    result["Total Columns"] = sum([len(result["tables"][name]["columns"]) for name in result["tables"].keys()])
    result["Total Rows"] = sum([result["tables"][name]["row_count"] for name in result["tables"].keys()])
    
    cursor.close()
    conn.close()
    return result


def fetch_mschema(dir: str, name: str):
    schema_path = os.path.join(dir, f"{name}/{name}.sqlite.mschema")
    with open(schema_path, "r") as rf:
        mschema = rf.read()
    return mschema