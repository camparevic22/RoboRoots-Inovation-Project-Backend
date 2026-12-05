from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

MAIL = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

class KorisnikIn(BaseModel):
    ime: str = Field(min_length=1, max_length=40)
    prezime: str = Field(min_length=1, max_length=40)
    mail: str = Field(min_length=5, max_length=100, pattern=MAIL)
    korisnickoime: str = Field(min_length=1, max_length=40)
    lozinka: str = Field(min_length=8, max_length=128)

class KorisnikUpdate(BaseModel):
    ime: str = Field(min_length=1, max_length=40)
    prezime: str = Field(min_length=1, max_length=40)
    mail: str = Field(min_length=5, max_length=100, pattern=MAIL)
    korisnickoime: str = Field(min_length=1, max_length=40)
    lozinka: str | None = Field(default=None, min_length=8, max_length=128, description="Ostavi prazno da lozinka ostane ista")
    uloga: Literal["korisnik", "admin"] = "korisnik"

class KorisnikOut(BaseModel):
    idkorisnika: int
    ime: str
    prezime: str
    mail: str
    korisnickoime: str
    avatar: str | None = None


class AvatarIn(BaseModel):
    avatar: str | None = Field(default=None, max_length=500, pattern=r"^https://")


class KorisnikLogin(BaseModel):
    korisnickoime: str
    lozinka: str



class PostIn(BaseModel):
    naziv: str = Field(min_length=1, max_length=100)
    opis: str = Field(min_length=1, max_length=1000)
    slika: str | None = None

class PostOut(BaseModel):
    idobjave: int
    idkorisnika: int
    naziv: str
    opis: str
    slika: str | None = None
    datum: datetime
    broj_lajkova: int = 0
    lajkovano: bool = False
    broj_komentara: int = 0


class FeedPostOut(PostOut):
    korisnickoime: str

class LikeOut(BaseModel):
    lajkovano: bool
    broj_lajkova: int

class CommentIn(BaseModel):
    tekst: str = Field(min_length=1, max_length=500)

class CommentOut(BaseModel):
    idkomentara: int
    idobjave: int
    idkorisnika: int
    tekst: str
    datum: datetime