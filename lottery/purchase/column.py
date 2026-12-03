import sqlite3
createColumn = '''
    ALTER TABLE lottery
    ADD COLUMN purchase_section TEXT DEFAULT NONE NOT NULL
'''