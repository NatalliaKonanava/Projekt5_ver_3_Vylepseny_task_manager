from db_functions import (
    pripojeni_db,
    vytvoreni_tabulky,
    pridat_ukol_db,
    zobrazit_ukoly_db,
    aktualizovat_ukol_db,
    odstranit_ukol_db,
)


def ui_pridat_ukol(conn):
    nazev = input("Zadej název úkolu: ").strip()
    popis = input("Zadej popis úkolu: ").strip()
    try:
        pridat_ukol_db(conn, nazev, popis)
        print("Úkol byl úspěšně přidán.")
    except ValueError as e:
        print(f"Chyba: {e}")
    except Exception as e:
        print(f"Neočekávaná chyba při přidání: {e}")


def ui_zobrazit_ukoly(conn):
    try:
        ukoly = zobrazit_ukoly_db(conn)
        if not ukoly:
            print("Seznam úkolů je prázdný.")
            return
        print("\nSeznam úkolů:")
        print("-" * 60)
        for u in ukoly:
            print(f"ID: {u['id']}")
            print(f"Název: {u['nazev']}")
            print(f"Popis: {u['popis']}")
            print(f"Stav: {u['stav']}")
            print(f"Datum vytvoření: {u['datum_vytvoreni']}")
            print("-" * 60)
    except Exception as e:
        print(f"Chyba při načítání úkolů: {e}")


def ui_aktualizovat_ukol(conn):
    try:
        id_text = input("Zadej ID úkolu: ").strip()
        try:
            id_ukolu = int(id_text)
        except ValueError:
            print("Neplatné ID — zadej celé číslo.")
            return

        novy_stav = input("Zadej nový stav (Probíhá/Hotovo): ").strip()
        try:
            updated = aktualizovat_ukol_db(conn, id_ukolu, novy_stav)
            if updated:
                print("Úkol byl aktualizován.")
            else:
                print("Úkol s tímto ID neexistuje.")
        except ValueError as e:
            print(f"Chyba: {e}")
    except Exception as e:
        print(f"Neočekávaná chyba při aktualizaci: {e}")


def ui_odstranit_ukol(conn):
    try:
        id_text = input("Zadej ID úkolu: ").strip()
        try:
            id_ukolu = int(id_text)
        except ValueError:
            print("Neplatné ID — zadej celé číslo.")
            return

        potvrzeni = input("Opravdu chceš smazat úkol? (a/n): ").strip().lower()
        if potvrzeni != "a":
            print("Smazání zrušeno.")
            return

        deleted = odstranit_ukol_db(conn, id_ukolu)
        if deleted:
            print("Úkol byl odstraněn.")
        else:
            print("Úkol s tímto ID neexistuje.")
    except Exception as e:
        print(f"Neočekávaná chyba při odstraňování: {e}")


def hlavni_menu():
    conn = pripojeni_db()
    if not conn:
        print("Nelze se připojit k DB. Zkontroluj .env a běžící MySQL server.")
        return

    try:
        vytvoreni_tabulky(conn)
    except Exception as e:
        print(f"Chyba při vytváření tabulky: {e}")
        conn.close()
        return

    while True:
        print("\nHlavní menu:")
        print("1. Přidat úkol")
        print("2. Zobrazit úkoly")
        print("3. Aktualizovat úkol")
        print("4. Odstranit úkol")
        print("5. Ukončit program")

        volba = input("Vyber možnost (1–5): ").strip()
        if volba == "1":
            ui_pridat_ukol(conn)
        elif volba == "2":
            ui_zobrazit_ukoly(conn)
        elif volba == "3":
            ui_aktualizovat_ukol(conn)
        elif volba == "4":
            ui_odstranit_ukol(conn)
        elif volba == "5":
            print("Ukončuji program.")
            break
        else:
            print("Neplatná volba.")

    conn.close()


if __name__ == "__main__":
    hlavni_menu()