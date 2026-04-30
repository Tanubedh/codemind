from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import ast
import os
import openai

from backend import models, schemas
from backend.database import SessionLocal, engine


models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def generate_ai_feedback(error_count, hint):
    if error_count == 0:
        return "Your code is correct. Well done."

    if "unexpected EOF" in hint:
        return "You may have forgotten to close a bracket or string."

    if "invalid syntax" in hint:
        return "There is a syntax error. Check your code structure."

    if "indentation" in hint.lower():
        return "Check indentation. Python requires proper spacing."

    return "There is an error. Try reviewing your code."

def get_ai_response(code):
    try:
        response = client.chat.completions.create(
            model="gpt-4-mini",
            messages=[
                {"role": "system", "content": "You are a helpful coding teacher."},
                {"role": "user", "content": f"Explain errors in this code simply and suggest a fix:\n{code}"}
            ]
        )
        return response.choices[0].message.content
    except Exception:
        return "AI service not available right now."

@app.get("/")
def home():
    return FileResponse("frontend/index.html")

@app.post("/submit")
def submit_code(data: schemas.CodeInput, db: Session = Depends(get_db)):
    error_count = 0
    hint = "No syntax errors"

    try:
        ast.parse(data.code)
    except SyntaxError as e:
        error_count = 1
        hint = f"Syntax error at line {e.lineno}: {e.msg}"
    except Exception:
        error_count = 1
        hint = "Unknown error"

    frustration_score = (error_count * 0.6) + (data.time_taken * 0.4)

    if error_count > 1:
        feedback = "You are making repeated mistakes. Try again calmly."
    elif error_count == 1:
        feedback = "Small mistake found. You are close."
    else:
        feedback = "Good job. No errors found."

    ai_feedback = generate_ai_feedback(error_count, hint)

    ai_real = get_ai_response(data.code)

    submission = models.CodeSubmission(
        code=data.code,
        error_count=error_count,
        time_taken=data.time_taken,
        frustration_score=frustration_score
    )

    db.add(submission)
    db.commit()
    db.refresh(submission)

    return {
        "errors": error_count,
        "frustration": frustration_score,
        "feedback": feedback,
        "hint": hint,
        "ai_explanation": ai_feedback,
        "ai_real": ai_real
    }