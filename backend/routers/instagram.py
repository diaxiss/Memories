import sqlite3
from pydantic import BaseModel
from fastapi import APIRouter

instaRouter = APIRouter()

class SearchModel(BaseModel):
    type: str | None
    sort: str
    fromDate: str | None
    toDate: str | None
    limit: int = 50
    offset: int = 0
    channel_id: int

def connect_to_db():
    con = sqlite3.connect('./data/instagram/database.db')
    cur = con.cursor()
    return con,cur

@instaRouter.get('/insta/channels')
def get_channels():
    con, cur = connect_to_db()

    channels = [channel[0] for channel in cur.execute('SELECT * FROM channel').fetchall()]
    result = {"channel": [{'id': channel} for channel in channels]}

    return {'data': result}

@instaRouter.get('/insta/channel/{channel_id}')
def get_channel_messages(channel_id: int, limit: int, offset: int):
    con, cur = connect_to_db()

    messages = cur.execute('''
        SELECT 
            m.id,
            u.name,
            m.type,
            m.content,
            m.timestamp
        FROM message m
        JOIN user u
            ON u.id = m.user_id
        WHERE channel_id = ?
        ORDER BY m.timestamp DESC
        LIMIT ?
        OFFSET ?
        ''', [channel_id, limit, offset]).fetchall()

    for i, message in enumerate(messages):
        messages[i] = dict(zip(['id', 'author', 'type', 'content', 'timestamp'], message))
        message = messages[i]

        reactions = cur.execute('SELECT u.name, reaction FROM reaction r JOIN user u ON r.user_id = u.id WHERE message_id = ?', [message['id']]).fetchall()
        reactions = [dict(zip(['author', 'reaction'], reaction)) for reaction in reactions]
        messages[i]['reactions'] = reactions

        if message['type'] == "PHOTO":
            photos = cur.execute('SELECT path FROM photo WHERE message_id = ?', [message['id']]).fetchall()
            photos = [{'path': photo[0]} for photo in photos]
            print(photos)
            messages[i]['photos'] = photos

        elif message['type'] == "SHARE":
            shared = cur.execute('SELECT creator, link, text FROM shared WHERE message_id = ?', [message['id']]).fetchall()
            shared = dict(zip(['author', 'url', 'description'], shared[0]))
            messages[i]['shared'] = shared

    return {'data': messages}

@instaRouter.post('/insta/search')
def parse_search(request: SearchModel):
    print(request)
    con, cur = connect_to_db()
    params = [request.channel_id]
    messages = f'''
        SELECT 
            m.id,
            u.name,
            m.type,
            m.content,
            m.timestamp
        FROM message m
        JOIN user u
            ON u.id = m.user_id
        WHERE channel_id = ?
    '''
    if request.fromDate is not None:

        messages += ' AND m.timestamp >= ?'
        params.append(request.fromDate)
    if request.toDate is not None:
        messages += ' AND m.timestamp <= ?'
        params.append(request.toDate)
    if request.type is not None:
        messages += ' AND type = ?'
        params.append(request.type)
    messages+= f''' ORDER BY m.timestamp {"DESC" if request.sort == "date_desc" else "ASC"}
        LIMIT ?
        OFFSET ?
        '''
    params.extend([request.limit, request.offset])
    print(params)
    messages = cur.execute(messages, params).fetchall()

    for i, message in enumerate(messages):
        messages[i] = dict(zip(['id', 'author', 'type', 'content', 'timestamp'], message))
        message = messages[i]

        reactions = cur.execute('SELECT u.name, reaction FROM reaction r JOIN user u ON r.user_id = u.id WHERE message_id = ?', [message['id']]).fetchall()
        reactions = [dict(zip(['author', 'reaction'], reaction)) for reaction in reactions]
        messages[i]['reactions'] = reactions

        if message['type'] == "PHOTO":
            photos = cur.execute('SELECT path FROM photo WHERE message_id = ?', [message['id']]).fetchall()
            photos = [{'path': photo[0]} for photo in photos]
            print(photos)
            messages[i]['photos'] = photos

        elif message['type'] == "SHARE":
            shared = cur.execute('SELECT creator, link, text FROM shared WHERE message_id = ?', [message['id']]).fetchall()
            shared = dict(zip(['author', 'url', 'description'], shared[0]))
            messages[i]['shared'] = shared

    return {'data': messages}


@instaRouter.get('/insta/users')
def get_users():
    ...