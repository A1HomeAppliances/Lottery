"""Purchase sections used by the customer login screen.

The list below is the single source of truth: the backend exposes it to the
web UI through ``rpc_config`` and validates the selection against it.

Running this module directly adds the ``purchase_section`` column to an
existing ``lottery.db`` (new databases get it from ``core.database``):

    python purchase/column.py
"""
import sqlite3

SECTIONS = [
    "مبلمان",
    "کالای خواب",
    "فرش",
    "لوازم خانگی",
    "چینی و بلور",
    "کالای دیجیتال",
    "لوستر",
    "پرده",
]
 
# Kept for backwards compatibility with older imports.
sections = SECTIONS

CREATE_COLUMN = """
    ALTER TABLE lottery
    ADD COLUMN purchase_section TEXT NOT NULL DEFAULT ''
"""


def add_purchase_section_column(database_path="lottery.db"):
    conn = sqlite3.connect(database_path)
    try:
        conn.execute(CREATE_COLUMN)
        conn.commit()
    except sqlite3.OperationalError as exc:
        # Running the migration twice is harmless.
        if "duplicate column" not in str(exc).lower():
            raise
    finally:
        conn.close()


if __name__ == "__main__":
    add_purchase_section_column()
