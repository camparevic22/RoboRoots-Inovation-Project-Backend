import hashlib
import hmac
import os

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row


load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

def _scrypt(lozinka: str, salt: bytes) -> bytes:
    return hashlib.scrypt(lozinka.encode(), salt=salt, n=2**14, r=8, p=5)

def get_connection():
    if not DATABASE_URL:
        raise RuntimeError("Nije postavljen DATABASE_URL u .env fajlu.")
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def init_db() -> None:
    with get_connection() as conn:
        conn.execute("SELECT 1")
    print("Radi baza")


#__________________________________________________________________________________________________
def hash_password(lozinka: str) -> str:
    salt = os.urandom(16)
    return f"{salt.hex()}:{_scrypt(lozinka, salt).hex()}"

def create_user(ime: str, prezime: str, mail: str, korisnickoime: str, lozinka: str) -> dict:
    with get_connection() as conn:
        return conn.execute(
            """
            INSERT INTO korisnik (ime, prezime, mail, korisnickoime, lozinka, uloga)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING idkorisnika, ime, prezime, mail, korisnickoime, uloga, avatar
            """,
            (ime, prezime, mail, korisnickoime, hash_password(lozinka), "korisnik"),
        ).fetchone()
#__________________________________________________________________________________________________


#__________________________________________________________________________________________________

def verify_password(lozinka: str, sacuvana: str) -> bool:
    salt_hex, hash_hex = sacuvana.split(":")
    return hmac.compare_digest(_scrypt(lozinka, bytes.fromhex(salt_hex)), bytes.fromhex(hash_hex))

def login_user(korisnickoime: str, lozinka: str) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT idkorisnika, ime, prezime, mail, korisnickoime, lozinka, uloga, avatar
            FROM korisnik
            WHERE korisnickoime = %s
            """,
            (korisnickoime,),
        ).fetchone()

    if row is None or not verify_password(lozinka, row["lozinka"]):
        return None

    del row["lozinka"]
    return row

#__________________________________________________________________________________________________


#__________________________________________________________________________________________________

def create_post(idkorisnika: int, naziv: str, opis: str, slika: str | None = None, trka: str | None = None) -> dict:
    with get_connection() as con:
        return con.execute(
            """
            INSERT INTO objava (idkorisnika, naziv, opis, slika)
            VALUES (%s, %s, %s, %s)
            RETURNING idobjave, idkorisnika, naziv, opis, slika, datum
            """,
            (idkorisnika, naziv, opis, slika)
        ).fetchone()

#__________________________________________________________________________________________________


#__________________________________________________________________________________________________

def list_posts(limit: int = 20, offset: int = 0) -> list[dict]:
    with get_connection() as con:
        return con.execute(
            """
            SELECT idobjave, idkorisnika, naziv, opis, slika, datum
            FROM objava
            ORDER BY datum DESC
            LIMIT %s OFFSET %s
            """,
            (limit, offset)
        ).fetchall()
