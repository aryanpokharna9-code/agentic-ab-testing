# This is the main backend server file
# It exposes APIs for headline delivery and click tracking

import sys
import os

from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from agents.graph import build_graph



# This ensures imports work correctly on Windows
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import random

from backend.database import SessionLocal, engine
from backend.models import Headline, Base



# Initialize FastAPI app
app = FastAPI()
# Build agentic AI graph once
agent_graph = build_graph()



app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend files
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Create database tables if they do not exist
Base.metadata.create_all(bind=engine)


def get_db():
    """
    Creates a new database session for each request
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

from fastapi import Depends

@app.get("/headline")
def get_headline(db: Session = Depends(get_db)):
    """
    Returns one headline and safely manages DB connection
    """

    headlines = db.query(Headline).all()

    if not headlines:
        h1 = Headline(text="Please hire Aryan")
        h2 = Headline(text="Aryan can add value to your team")
        db.add_all([h1, h2])
        db.commit()
        headlines = db.query(Headline).all()

    selected = random.choice(headlines)
    selected.impressions += 1
    db.commit()

    return {
        "id": selected.id,
        "text": selected.text
    }

@app.post("/click/{headline_id}/{action}")
def record_click(
    headline_id: int,
    action: str,
    db: Session = Depends(get_db)
):
    """
    Records Accept or Reject
    Then triggers agentic AI to decide next action
    """

    # Record user interaction
    headline = db.query(Headline).filter(Headline.id == headline_id).first()

    if not headline:
        return {"error": "Headline not found"}

    if action == "accept":
        headline.accepts += 1
    elif action == "reject":
        headline.rejects += 1

    db.commit()

    # ---------------- AGENTIC AI TRIGGER ----------------

    # Fetch all headlines
    headlines = db.query(Headline).all()

    # Prepare state for LangGraph
    state = {
        "headlines": headlines
    }

    # Run agent graph
    result = agent_graph.invoke(state)

    # If agent generated a new headline, deploy it
    if "new_headline" in result:
        new_text = result["new_headline"]

        # Avoid duplicate headlines
        exists = (
            db.query(Headline)
            .filter(Headline.text == new_text)
            .first()
        )

        if not exists:
            db.add(Headline(text=new_text))
            db.commit()

            print(f"[AGENT] New headline deployed: {new_text}")

    return {"status": "success"}


@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    with open("frontend/index.html", "r", encoding="utf-8") as f:
        return f.read()
