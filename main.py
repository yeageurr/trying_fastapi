from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, Column, Integer, Text, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

DATABASE_URL = "sqlite:///./notes.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

class Note(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(Text, nullable=False)
    content = Column(Text, nullable=False)
    pinned = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

app = FastAPI()

def note_response(note: Note):
  return {
    "id": note.id,
    "title": note.title,
    "content": note.content,
    "pinned": note.pinned,
    "created_at": note.created_at,
    "updated_at": note.updated_at,
  }


@app.post("/notes")
def create_note(title: str, content: str):
  db = SessionLocal()

  note = Note(title=title, content=content)
  db.add(note)
  db.commit()
  db.refresh(note)

  return note_response(note)


@app.get("/notes")
def get_notes():
  db = SessionLocal()
  notes = db.query(Note).order_by(Note.created_at.desc()).all()
  return [note_response(note) for note in notes]


@app.get("/notes/{note_id}")
def get_note(note_id: int):
  db = SessionLocal()
  note = db.query(Note).filter(Note.id == note_id).first()

  if not note:
      raise HTTPException(status_code=404, detail="Note not found")

  return note_response(note)


@app.put("/notes/{note_id}")
def update_note(note_id: int, title: str, content: str):
  db = SessionLocal()
  note = db.query(Note).filter(Note.id == note_id).first()

  if not note:
      raise HTTPException(status_code=404, detail="Note not found")

  note.title = title
  note.content = content
  note.updated_at = datetime.utcnow()

  db.commit()
  db.refresh(note)

  return note_response(note)


@app.delete("/tasks/{note_id}")
def delete_note(note_id: int):
  db = SessionLocal()
  note = db.query(Note).filter(Note.id == note_id).first()

  if not note:
      raise HTTPException(status_code=404, detail="Note not found")

  db.delete(note)
  db.commit()

  return note_response(note)


@app.patch("/notes/{note_id}/pinned")
def toggle_pinned(note_id: int):
  db = SessionLocal()
  note = db.query(Note).filter(Note.id == note_id).first()

  if not note:
      raise HTTPException(status_code=404, detail="Note not found")

  note.pinned = not note.pinned
  note.updated_at = datetime.utcnow()

  db.commit()
  db.refresh(note)

  return note_response(note)


@app.get("/notes/pinned")
def get_pinned_notes():
  db = SessionLocal()
  notes = db.query(Note).filter(Note.pinned == True).order_by(Note.updated_at.desc()).all()
  return [note_response(note) for note in notes]


