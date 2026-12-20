import sqlite3
from enum import Enum
from pydantic import BaseModel
from fastapi import APIRouter, Depends

snapRouter = APIRouter()

class Filetype(Enum):
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"

class SearchParams(BaseModel):
    sort: str
    type: str | None = None
    fromDate: str | None = None
    toDate: str | None = None
    limit: int | None = 20
    offset: int | None = 0

def openCon() -> tuple:
    con = sqlite3.connect("./data/snapchat/database.db")
    cur = con.cursor()
    return con, cur

def getByType(filetype: Filetype = Filetype.IMAGE) -> dict:
    con, cur = openCon()

    rows = cur.execute('''
        SELECT *
        FROM messages
        WHERE type = ?
        ORDER BY timestamp DESC
    ''', [filetype.value]).fetchall()

    return {
        "data": [
            {
                "filename": filename,
                "type": filetype,
                "timestamp": timestamp,
            }
            for filename, filetype, timestamp in rows
        ]
    }

@snapRouter.get('/snap/all')
def fetchAll(limit: str, offset: str):
    con, cur = openCon()

    rows = cur.execute('''
        SELECT filename, type, timestamp
        FROM messages
        ORDER BY timestamp DESC
        LIMIT ?
        OFFSET ?
    ''', [limit, offset]).fetchall()

    return {
        "data": [
            {
                "filename": filename,
                "type": filetype,
                "timestamp": timestamp,
            }
            for filename, filetype, timestamp in rows
        ]
    }

@snapRouter.get('/snap/images')
def fetchImages():
    return getByType(Filetype.IMAGE)

@snapRouter.get('/snap/videos')
def fetchVideos():
    return getByType(Filetype.VIDEO)

@snapRouter.get('/snap/audio')
def fetchAudios():
    return getByType(Filetype.AUDIO)

@snapRouter.get('/snap/search')
def searchFiles(request: SearchParams = Depends()):
    con, cur = openCon()

    query = '''
        SELECT *
        FROM messages 
    '''

    params = []

    conditions = []

    if request.type or request.fromDate or request.toDate:
        query += "WHERE "

    if request.type:
        conditions.append("type = ? ")
        params.append(request.type)

    if request.fromDate:
        conditions.append("timestamp >= ? ")
        params.append(request.fromDate)

    if request.toDate:
        conditions.append("timestamp <= ? ")
        params.append(request.toDate)
    query+=" AND ".join(conditions)

    query+="ORDER BY timestamp "
    query+="ASC " if request.sort == "date_asc" else "DESC "
    query+="LIMIT ? OFFSET ?"
    params.extend([request.limit, request.offset])
    
    rows = cur.execute(query, params)

    return {
        "data": [
            {
                "filename": filename,
                "type": filetype,
                "timestamp": timestamp,
            }
            for filename, filetype, timestamp in rows
        ]
    }