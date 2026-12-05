import os
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from psycopg.errors import UniqueViolation
import psycopg
from dotenv import dotenv_values
from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from psycopg.errors import ForeignKeyViolation
from app import db

from app.schemas import KorisnikIn, KorisnikLogin, KorisnikOut,NotificationOut, KorisnikProfileUpdate, PostIn, PostOut, CommentStatusOut, FeedPostOut, LikeOut, CommentIn, CommentOut



@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield

app = FastAPI(
    title="RoboRoots",
    description="Backend",
    version="0.1.0",
    lifespan=lifespan,
)


raw_origins = os.getenv(
    "ALLOWED_ORIGINS",
    "http://127.0.0.1:5500,http://localhost:5500,http://localhost:3000,"
)
allowed_origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
#__________________________________________________________________________________________________

@app.post("/korisnici", response_model=KorisnikOut,status_code=201, tags = ["korisnici"])
def create_korisnik(korisnik: KorisnikIn):
    try:
        return db.create_user(
            korisnik.ime,
            korisnik.prezime,
            korisnik.mail,
            korisnik.korisnickoime,
            korisnik.lozinka,
        )
    except UniqueViolation:
        raise HTTPException(
            status_code=409,
            detail="Korisnik sa tim mailom ili korisničkim imenom već postoji.",
        )
#__________________________________________________________________________________________________


@app.post("/korisnici/login", response_model=KorisnikOut, tags=["korisnici"])
def login_korisnik(korisnik: KorisnikLogin):
    user = db.login_user(
        korisnik.korisnickoime,
        korisnik.lozinka,
    )
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Pogrešno korisničko ime ili lozinka.",
        )
    return user
#__________________________________________________________________________________________________




@app.post("/korisnici/{idkorisnika}/posts", response_model=PostOut, status_code=201, tags=["postovi"])
def create_post(idkorisnika: int, objava: PostIn):
    try:
        return db.create_post(
            idkorisnika,
            objava.naziv,
            objava.opis,
            objava.slika,
        )
    except ForeignKeyViolation:
        raise HTTPException(
            status_code=404,
            detail="Korisnik sa tim ID-jem ne postoji.",
        )

#__________________________________________________________________________________________________

@app.get("/posts", response_model=list[PostOut], tags=["postovi"])
def list_posts(limit: int = 20, offset: int = 0):
    return db.list_posts(limit, offset)



@app.get("/posts", response_model=list[PostOut], tags=["postovi"])
def list_posts(limit: int = 20, offset: int = 0):
    return db.list_posts(limit, offset)



@app.get("/posts/{idobjave}/like", response_model=LikeOut, tags=["postovi"])
def get_like_status(idobjave: int, idkorisnika: int):
    return db.get_like_status(idobjave, idkorisnika)

@app.get("/posts/{idobjave}/comment", response_model=CommentStatusOut, tags=["postovi"])
def get_comment_status(idobjave: int, idkorisnika: int):
    return db.get_comment_status(idobjave, idkorisnika)

#__________________________________________________________________________________________________


@app.post("/posts/{idobjave}/like", response_model=LikeOut, tags=["postovi"])
def toggle_like(idobjave: int, idkorisnika: int):
    return db.toggle_like(idobjave, idkorisnika)



@app.get("/posts/{idobjave}/comments", response_model=list[CommentOut], tags=["komentari"])
def list_comments(idobjave: int):
    return db.list_comments(idobjave)



@app.post("/posts/{idobjave}/comments", response_model=CommentOut, tags=["komentari"])
def create_comment(idobjave: int, idkorisnika: int, payload: CommentIn):
    return db.create_comment(idobjave, idkorisnika, payload.tekst)

#__________________________________________________________________________________________________


@app.get("/posts/{idkorisnika}/posts", response_model=list[PostOut], tags=["postovi"])
def list_myposts(idkorisnika: int, limit: int = 20, offset: int = 0):
    return db.list_myposts(idkorisnika, limit, offset)


@app.put("/korisnici/{idkorisnika}", response_model=KorisnikOut, tags=["korisnici"])
def update_korisnik(idkorisnika: int, podaci: KorisnikProfileUpdate):
    try:
        user = db.update_user(idkorisnika, podaci.ime, podaci.prezime, podaci.mail, podaci.korisnickoime, podaci.lozinka, podaci.avatar,
        )
        if not user:
            raise HTTPException(status_code=404, detail="Korisnik ne postoji.")
        return user
    except UniqueViolation:
        raise HTTPException(
            status_code=409,
            detail="Korisnik sa tim mailom ili korisničkim imenom već postoji.",
        )

#__________________________________________________________________________________________________


@app.delete("/posts/{idobjave}", status_code=204, tags=["postovi"])
def delete_post(idobjave: int):
    obrisano = db.delete_post(idobjave)
    if not obrisano:
        raise HTTPException(
            status_code=404,
            detail="Objava sa tim ID-jem ne postoji.",
        )
    return Response(status_code=204)


@app.get("/korisnici/{idkorisnika}/notifications", response_model=list[NotificationOut], tags=["obavestenja"])
def list_notifications(idkorisnika: int, limit: int = 30):
    return db.list_notifications(idkorisnika, limit)