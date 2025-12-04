import os
from contextlib import closing
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import Error

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "task_manager_db")


def pripojeni_db(db_name: str | None = None):
    """
    Připojí se k MySQL. Pokud db_name není zadané, použije DB_NAME z .env.
    Vrací aktivní connection nebo None.
    """
    db_to_use = db_name or DB_NAME
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=db_to_use,
            autocommit=False
        )
        return conn
    except Error as e:
        # Pokud se nepodaří připojit protože DB neexistuje, pokusíme se ji vytvořit
        # (pokud db_to_use == DB_NAME). Jinak vracíme None.
        err_msg = str(e).lower()
        if "unknown database" in err_msg or "database doesn't exist" in err_msg:
            try:
                # připojíme se bez DB a vytvoříme ji
                conn = mysql.connector.connect(
                    host=DB_HOST,
                    user=DB_USER,
                    password=DB_PASSWORD
                )
                with closing(conn.cursor()) as cur:
                    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{db_to_use}`;")
                    conn.commit()
                conn.close()
                # nyní se zkusíme připojit znovu
                return pripojeni_db(db_name=db_to_use)
            except Error as e2:
                print(f"Chyba při vytváření databáze {db_to_use}: {e2}")
                return None
        print(f"Chyba při připojení k databázi: {e}")
        return None


def vytvoreni_tabulky(conn):
    """Vytvoří tabulku ukoly v připojené DB (pokud neexistuje)."""
    if not conn:
        raise RuntimeError("Žádné připojení k DB pro vytvoření tabulky.")
    create_sql = """
        CREATE TABLE IF NOT EXISTS ukoly (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nazev VARCHAR(255) NOT NULL,
            popis TEXT NOT NULL,
            stav ENUM('Nezahájeno', 'Probíhá', 'Hotovo') DEFAULT 'Nezahájeno',
            datum_vytvoreni TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """
    try:
        with closing(conn.cursor()) as cur:
            cur.execute(create_sql)
            conn.commit()
    except Error as e:
        conn.rollback()
        raise



# CRUD funkce


def pridat_ukol_db(conn, nazev: str, popis: str, stav: str = "Nezahájeno") -> bool:
    """Vloží nový úkol. Vrací True pokud vloženo, jinak vyhodí ValueError."""
    if not nazev or not popis:
        raise ValueError("Název a popis nesmí být prázdné.")
    if stav not in ("Nezahájeno", "Probíhá", "Hotovo"):
        raise ValueError("Neplatný stav úkolu.")
    try:
        with closing(conn.cursor()) as cur:
            cur.execute(
                "INSERT INTO ukoly (nazev, popis, stav) VALUES (%s, %s, %s)",
                (nazev, popis, stav)
            )
            conn.commit()
        return True
    except Error as e:
        conn.rollback()
        raise


def zobrazit_ukoly_db(conn):
    """Vrátí seznam slovníků s úkoly (všechny řádky)."""
    try:
        with closing(conn.cursor(dictionary=True)) as cur:
            cur.execute("SELECT id, nazev, popis, stav, datum_vytvoreni FROM ukoly ORDER BY datum_vytvoreni DESC;")
            rows = cur.fetchall()
        return rows
    except Error as e:
        raise


def aktualizovat_ukol_db(conn, id_ukolu: int, novy_stav: str) -> bool:
    """Aktualizuje stav úkolu. Vrací True pokud byl aktualizován (rowcount>0) nebo False."""
    if novy_stav not in ("Probíhá", "Hotovo"):
        raise ValueError("Neplatný stav úkolu.")
    try:
        with closing(conn.cursor()) as cur:
            cur.execute("UPDATE ukoly SET stav = %s WHERE id = %s;", (novy_stav, id_ukolu))
            conn.commit()
            return cur.rowcount > 0
    except Error as e:
        conn.rollback()
        raise


def odstranit_ukol_db(conn, id_ukolu: int) -> bool:
    """Odstraní úkol podle ID. Vrací True pokud byl smazán."""
    try:
        with closing(conn.cursor()) as cur:
            cur.execute("DELETE FROM ukoly WHERE id = %s;", (id_ukolu,))
            conn.commit()
            return cur.rowcount > 0
    except Error as e:
        conn.rollback()
        raise