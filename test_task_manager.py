# test_task_manager.py
import os
import pytest
from db_functions import (
    pripojeni_db,
    vytvoreni_tabulky,
    pridat_ukol_db,
    zobrazit_ukoly_db,
    aktualizovat_ukol_db,
    odstranit_ukol_db,
)

from dotenv import load_dotenv
load_dotenv()

TEST_DB = os.getenv("DB_TEST_NAME", "task_manager_test")


@pytest.fixture(scope="session")
def conn_session():
    """Připojí se k testovací DB (vytvoří ji pokud neexistuje) a vrátí connection. Uzavřeno na konci session."""
    conn = pripojeni_db(db_name=TEST_DB)
    if not conn:
        pytest.skip("Nelze se připojit k testovací DB.")
    vytvoreni_tabulky(conn)
    yield conn
    conn.close()


@pytest.fixture(autouse=True)
def cleanup(conn_session):
    """Vyčistí tabulku před a po každém testu."""
    with conn_session.cursor() as cur:
        cur.execute("DELETE FROM ukoly;")
        conn_session.commit()
    yield
    with conn_session.cursor() as cur:
        cur.execute("DELETE FROM ukoly;")
        conn_session.commit()


def test_pridat_ukol_pozitivni(conn_session):
    result = pridat_ukol_db(conn_session, "Testovací úkol", "Popis testu")
    assert result is True

    # ověření, že opravdu existuje v DB
    with conn_session.cursor() as cur:
        cur.execute("SELECT nazev, popis FROM ukoly WHERE nazev = %s;", ("Testovací úkol",))
        row = cur.fetchone()
    assert row is not None
    assert row[0] == "Testovací úkol"


def test_pridat_ukol_negativni(conn_session):
    with pytest.raises(ValueError):
        pridat_ukol_db(conn_session, "", "Popis bez názvu")


def test_aktualizovat_ukol_pozitivni(conn_session):
    pridat_ukol_db(conn_session, "Update test", "Testujeme update")
    with conn_session.cursor() as cur:
        cur.execute("SELECT id FROM ukoly WHERE nazev = %s;", ("Update test",))
        id_ukolu = cur.fetchone()[0]

    result = aktualizovat_ukol_db(conn_session, id_ukolu, "Hotovo")
    assert result is True

    # ověření v DB
    with conn_session.cursor() as cur:
        cur.execute("SELECT stav FROM ukoly WHERE id = %s;", (id_ukolu,))
        stav = cur.fetchone()[0]
    assert stav == "Hotovo"


def test_aktualizovat_ukol_negativni(conn_session):
    with pytest.raises(ValueError):
        aktualizovat_ukol_db(conn_session, 1, "Špatný stav")


def test_odstranit_ukol_pozitivni(conn_session):
    pridat_ukol_db(conn_session, "Smazat test", "Tento úkol bude smazán")
    with conn_session.cursor() as cur:
        cur.execute("SELECT id FROM ukoly WHERE nazev = %s;", ("Smazat test",))
        id_ukolu = cur.fetchone()[0]

    result = odstranit_ukol_db(conn_session, id_ukolu)
    assert result is True

    # ověření že byl smazán
    with conn_session.cursor() as cur:
        cur.execute("SELECT * FROM ukoly WHERE id = %s;", (id_ukolu,))
        row = cur.fetchone()
    assert row is None


def test_odstranit_ukol_negativni(conn_session):
    result = odstranit_ukol_db(conn_session, 999999)
    assert result is False
