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

class KorisnikProfileUpdate(BaseModel):
    ime: str = Field(min_length=1, max_length=40)
    prezime: str = Field(min_length=1, max_length=40)
    mail: str = Field(min_length=5, max_length=100, pattern=MAIL)
    korisnickoime: str = Field(min_length=1, max_length=40)
    lozinka: str | None = Field(default=None, min_length=8, max_length=128)
    avatar: str | None = None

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
    korisnickoime: str | None = None
    avatar: str | None = None
    naziv: str
    opis: str
    slika: str | None = None
    datum: datetime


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

class CommentStatusOut(BaseModel):
    komentarisao: bool
    broj_komentara: int


class NotificationOut(BaseModel):
    tip: Literal["lajk", "komentar"]
    idobjave: int
    naziv_objave: str
    idkorisnika: int
    korisnickoime: str
    avatar: str | None = None
    tekst: str | None = None
    datum: datetime