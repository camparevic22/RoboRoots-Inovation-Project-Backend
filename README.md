# RoboRoots backend

REST API za RoboRoots, aplikaciju za deljenje objava: nalozi, objave, lajkovi, komentari i obaveštenja. Napravljen u FastAPI-ju, sa PostgreSQL bazom.

Frontend: [RoboRoots-Inovation-Project-Frontend](https://github.com/camparevic22/RoboRoots-Inovation-Project-Frontend)

## Tehnologije

- Python 3.11 ili noviji
- FastAPI i Uvicorn
- PostgreSQL (psycopg 3)
- python-dotenv

## Pokretanje

```bash
git clone https://github.com/camparevic22/RoboRoots-Inovation-Project-Backend.git
cd RoboRoots-Inovation-Project-Backend

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Napravi `.env` fajl u korenu projekta:

```
DATABASE_URL=postgresql://korisnik:lozinka@localhost:5432/roboroots
ALLOWED_ORIGINS=http://127.0.0.1:5500,http://localhost:5500
```

`DATABASE_URL` je obavezan. `ALLOWED_ORIGINS` je opcion i podrazumevano već sadrži adrese iz primera i `http://localhost:3000`.

Napravi bazu i tabele (SQL iz odeljka ispod sačuvaj kao `schema.sql`), pa pokreni server:

```bash
createdb roboroots
psql -d roboroots -f schema.sql
uvicorn app.main:app --reload
```

API je na <http://127.0.0.1:8000>, a interaktivna dokumentacija na <http://127.0.0.1:8000/docs>.

## Šema baze

Šema je rekonstruisana iz upita u `app/db.py`. Ako već imate svoju bazu, ona ima prednost.

```sql
CREATE TABLE korisnik (
    idkorisnika   SERIAL PRIMARY KEY,
    ime           VARCHAR(40)  NOT NULL,
    prezime       VARCHAR(40)  NOT NULL,
    mail          VARCHAR(100) NOT NULL UNIQUE,
    korisnickoime VARCHAR(40)  NOT NULL UNIQUE,
    lozinka       TEXT         NOT NULL,
    uloga         VARCHAR(20)  NOT NULL DEFAULT 'korisnik',
    avatar        TEXT
);

CREATE TABLE objava (
    idobjave    SERIAL PRIMARY KEY,
    idkorisnika INTEGER      NOT NULL REFERENCES korisnik ON DELETE CASCADE,
    naziv       VARCHAR(100) NOT NULL,
    opis        VARCHAR(1000) NOT NULL,
    slika       TEXT,
    datum       TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE lajk (
    idobjave    INTEGER     NOT NULL REFERENCES objava ON DELETE CASCADE,
    idkorisnika INTEGER     NOT NULL REFERENCES korisnik ON DELETE CASCADE,
    datum       TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (idobjave, idkorisnika)
);

CREATE TABLE komentar (
    idkomentara SERIAL PRIMARY KEY,
    idobjave    INTEGER     NOT NULL REFERENCES objava ON DELETE CASCADE,
    idkorisnika INTEGER     NOT NULL REFERENCES korisnik ON DELETE CASCADE,
    tekst       VARCHAR(500) NOT NULL,
    datum       TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

## Rute

| Metoda | Putanja | Ulaz | Namena |
|---|---|---|---|
| POST | `/korisnici` | JSON: `ime`, `prezime`, `mail`, `korisnickoime`, `lozinka` (8 do 128 znakova) | Registracija |
| POST | `/korisnici/login` | JSON: `korisnickoime`, `lozinka` | Prijava |
| PUT | `/korisnici/{idkorisnika}` | JSON: podaci naloga, opciono `lozinka` i `avatar` | Izmena naloga |
| GET | `/korisnici/{idkorisnika}/notifications` | `?limit=` | Obaveštenja o lajkovima i komentarima |
| GET | `/posts` | `?limit=&offset=` | Sve objave, najnovije prve |
| POST | `/korisnici/{idkorisnika}/posts` | JSON: `naziv`, `opis`, opciono `slika` | Nova objava |
| GET | `/posts/{idkorisnika}/posts` | `?limit=&offset=` | Objave jednog korisnika |
| DELETE | `/posts/{idobjave}` | | Brisanje objave |
| GET | `/posts/{idobjave}/like` | `?idkorisnika=` | Stanje lajka |
| POST | `/posts/{idobjave}/like` | `?idkorisnika=` | Dodavanje ili uklanjanje lajka |
| GET | `/posts/{idobjave}/comment` | `?idkorisnika=` | Broj komentara i da li je korisnik komentarisao |
| GET | `/posts/{idobjave}/comments` | | Lista komentara |
| POST | `/posts/{idobjave}/comments` | `?idkorisnika=`, JSON: `tekst` (do 500 znakova) | Novi komentar |

## Struktura

```
.
├── app/
│   ├── main.py       # FastAPI aplikacija, CORS i rute
│   ├── db.py         # Konekcija i SQL upiti
│   └── schemas.py    # Pydantic modeli
├── requirements.txt
└── __init__.py       # Provera verzije Pythona
```

## Poznata ograničenja

- Nema autentifikacije posle prijave: rute veruju prosleđenom ID-ju, pa API nije spreman za javnu upotrebu.
- Lista komentara ne vraća korisničko ime autora.

Lozinke se čuvaju heširane (scrypt sa nasumičnim saltom).
