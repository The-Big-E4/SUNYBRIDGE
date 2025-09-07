
from fastapi import Depends
from sqlmodel import Session
from .db import get_session

def get_db() -> Session:
    return Depends(get_session)


