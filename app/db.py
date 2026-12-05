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
            SELECT o.idobjave, o.idkorisnika, k.korisnickoime, k.avatar, o.naziv, o.opis, o.slika, o.datum
            FROM objava o
            JOIN korisnik k ON o.idkorisnika = k.idkorisnika
            ORDER BY o.datum DESC
            LIMIT %s OFFSET %s
            """,
            (limit, offset),
        ).fetchall()

def get_like_status(idobjave: int, idkorisnika: int) -> dict:
    with get_connection() as con:
        broj = con.execute(
            "SELECT COUNT(*) AS cnt FROM lajk WHERE idobjave = %s",
            (idobjave,),
        ).fetchone()["cnt"]
        postoji = con.execute(
            "SELECT 1 FROM lajk WHERE idobjave = %s AND idkorisnika = %s",
            (idobjave, idkorisnika),
        ).fetchone()
        return {
            "lajkovano": postoji is not None,
            "broj_lajkova": broj,
        }

def toggle_like(idobjave: int, idkorisnika: int) -> dict:
    with get_connection() as con:
        postoji = con.execute(
            "SELECT 1 FROM lajk WHERE idobjave = %s AND idkorisnika = %s",
            (idobjave, idkorisnika)
        ).fetchone()

        if postoji:
            con.execute(
                "DELETE FROM lajk WHERE idobjave = %s AND idkorisnika = %s",
                (idobjave, idkorisnika)
            )
            lajkovano = False
        else:
            con.execute(
                "INSERT INTO lajk (idobjave, idkorisnika) VALUES (%s, %s)",
                (idobjave, idkorisnika)
            )
            lajkovano = True

        broj = con.execute(
            "SELECT COUNT(*) AS cnt FROM lajk WHERE idobjave = %s",
            (idobjave,)
        ).fetchone()["cnt"]

        return {"lajkovano": lajkovano, "broj_lajkova": broj}

#__________________________________________________________________________________________________


#__________________________________________________________________________________________________


def get_comment_status(idobjave: int, idkorisnika: int) -> dict:
    with get_connection() as con:
        broj = con.execute(
            "SELECT COUNT(*) AS cnt FROM komentar WHERE idobjave = %s",
            (idobjave,),
        ).fetchone()["cnt"]
        postoji = con.execute(
            "SELECT 1 FROM komentar WHERE idobjave = %s AND idkorisnika = %s",
            (idobjave, idkorisnika),
        ).fetchone()
        return {
            "komentarisao": postoji is not None,
            "broj_komentara": broj,
        }

def list_comments(idobjave: int) -> list[dict]:
    with get_connection() as con:
        return con.execute(
            """
            SELECT idkomentara, idobjave, idkorisnika, tekst, datum
            FROM komentar
            WHERE idobjave = %s
            ORDER BY datum ASC
            """,
            (idobjave,)
        ).fetchall()

    
def create_comment(idobjave: int, idkorisnika: int, tekst: str) -> dict:
    with get_connection() as con:
        return con.execute(
            """
            INSERT INTO komentar (idobjave, idkorisnika, tekst)
            VALUES (%s, %s, %s)
            RETURNING idkomentara, idobjave, idkorisnika, tekst, datum
            """,
            (idobjave, idkorisnika, tekst)
        ).fetchone()


#__________________________________________________________________________________________________


#__________________________________________________________________________________________________


def list_myposts(idkorisnika: int, limit: int = 20, offset: int = 0) -> list[dict]:
    with get_connection() as con:
        return con.execute(
            """
            SELECT idobjave, idkorisnika, naziv, opis, slika, datum
            FROM objava
            WHERE idkorisnika = %s
            LIMIT %s OFFSET %s
            """,
            (idkorisnika, limit, offset)
        ).fetchall()
    



def update_user(idkorisnika: int, ime: str, prezime: str, mail: str, korisnickoime: str, lozinka: str | None = None, avatar: str | None = None,
) -> dict | None:
    with get_connection() as conn:
        if lozinka:
            return conn.execute(
                """
                UPDATE korisnik
                SET ime = %s, prezime = %s, mail = %s, korisnickoime = %s, lozinka = %s, avatar = %s
                WHERE idkorisnika = %s
                RETURNING idkorisnika, ime, prezime, mail, korisnickoime, uloga, avatar
                """,
                (ime, prezime, mail, korisnickoime, hash_password(lozinka), avatar, idkorisnika),
            ).fetchone()

        return conn.execute(
            """
            UPDATE korisnik
            SET ime = %s, prezime = %s, mail = %s, korisnickoime = %s, avatar = %s
            WHERE idkorisnika = %s
            RETURNING idkorisnika, ime, prezime, mail, korisnickoime, uloga, avatar
            """,
            (ime, prezime, mail, korisnickoime, avatar, idkorisnika),
        ).fetchone()


#__________________________________________________________________________________________________


#__________________________________________________________________________________________________


def delete_post(idobjave: int) -> bool:
    with get_connection() as con:
        con.execute("DELETE FROM lajk WHERE idobjave = %s", (idobjave,))
        con.execute("DELETE FROM komentar WHERE idobjave = %s", (idobjave,))
        deleted = con.execute(
            """
            DELETE FROM objava
            WHERE idobjave = %s
            RETURNING idobjave
            """,
            (idobjave,),
        ).fetchone()
        return deleted is not None


def list_notifications(idkorisnika: int, limit: int = 30) -> list[dict]:
    with get_connection() as con:
        lajkovi = con.execute(
            """
            SELECT 'lajk' AS tip, o.idobjave, o.naziv AS naziv_objave,
                   k.idkorisnika, k.korisnickoime, k.avatar, NULL AS tekst, l.datum
            FROM lajk l
            JOIN objava o ON l.idobjave = o.idobjave
            JOIN korisnik k ON l.idkorisnika = k.idkorisnika
            WHERE o.idkorisnika = %s AND l.idkorisnika <> %s
            ORDER BY l.datum DESC
            LIMIT %s
            """,
            (idkorisnika, idkorisnika, limit)
        ).fetchall()

        komentari = con.execute(
            """
            SELECT 'komentar' AS tip, o.idobjave, o.naziv AS naziv_objave,
                   k.idkorisnika, k.korisnickoime, k.avatar, c.tekst, c.datum
            FROM komentar c
            JOIN objava o ON c.idobjave = o.idobjave
            JOIN korisnik k ON c.idkorisnika = k.idkorisnika
            WHERE o.idkorisnika = %s AND c.idkorisnika <> %s
            ORDER BY c.datum DESC
            LIMIT %s
            """,
            (idkorisnika, idkorisnika, limit)
        ).fetchall()

        sva = lajkovi + komentari
        sva.sort(key=lambda x: x["datum"], reverse=True)
        return sva[:limit]