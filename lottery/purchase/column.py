import sqlite3

def Query(query):
    cursor.execute(query)

createColumn = '''
    ALTER TABLE lottery
    ADD COLUMN purchase_section TEXT DEFAULT NONE NOT NULL
'''

conn = sqlite3.connect('lottery.db')
cursor = conn.cursor()

Query(createColumn)
conn.commit()

sections = [
    "مبلمان",
    "کالای خواب",
    "فرش",
    "لوازم خانکی",
    "چینی و بلور",
    "کالای دیجییتال",
    "لوستر",
    "پرده"
]