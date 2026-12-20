import sqlite3
import os
import re
import json
from enum import Enum
from datetime import datetime, timezone

class MessageType(Enum):
    SHARE = 0
    MESSAGE = 1
    PHOTO = 2

user_ids = {}

con = sqlite3.connect('database.db')
cur = con.cursor()


def createDB():
    global con, cur
    cur.execute('DROP TABLE IF EXISTS user')
    cur.execute('''
    CREATE TABLE user (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL
    )
    ''')

    cur.execute('DROP TABLE IF EXISTS channel')
    cur.execute('''
    CREATE TABLE channel (
        id INTEGER PRIMARY KEY AUTOINCREMENT
    )
    ''')

    cur.execute('DROP TABLE IF EXISTS message')
    cur.execute('''
    CREATE TABLE message (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        channel_id INTEGER NOT NULL,
        user_id INTEGER,
        content TEXT,
        type TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        FOREIGN KEY(channel_id) REFERENCES channel(id),
        FOREIGN KEY(user_id) REFERENCES user(id)
    )''')

    cur.execute('DROP TABLE IF EXISTS photo')
    cur.execute('''
    CREATE TABLE photo (
        message_id INTEGER NOT NULL,
        path TEXT NOT NULL,
        FOREIGN KEY(message_id) REFERENCES message(id)
    )
    ''')

    cur.execute('DROP TABLE IF EXISTS shared')
    cur.execute('''
    CREATE TABLE shared (
        message_id INTEGER NOT NULL,
        link TEXT,
        creator TEXT,
        text TEXT,
        FOREIGN KEY(message_id) REFERENCES message(id)
    )
    ''')

    cur.execute('DROP TABLE IF EXISTS reaction')
    cur.execute('''
    CREATE TABLE reaction (
        message_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        reaction TEXT NOT NULL,
        FOREIGN KEY(message_id) REFERENCES message(id),
        FOREIGN KEY(user_id) REFERENCES user(id)
    )
    ''')

def createChannel():
    global con, cur
    cur.execute('INSERT INTO channel VALUES (NULL)')
    id = cur.lastrowid
    return id

def removeChannel(channel_id):
    global con,cur
    cur.execute('DELETE FROM channel WHERE id = ?', [channel_id])


def getUserIds(participants: dict):
    global user_ids

    for item in participants or []:
        name = fix_encoding(item.get('name'))

        row = cur.execute(
            'SELECT id FROM user WHERE name = ?',
            (name,)
        ).fetchone()

        if row is None:
            cur.execute(
                'INSERT INTO user (name) VALUES (?)',
                [name]
            )
            user_id = cur.lastrowid
        else:
            user_id = row[0]

        user_ids[name] = user_id

def fix_encoding(text):
    if not isinstance(text, str):
        return text

    try:
        # Fix UTF-8 that was incorrectly decoded as Latin-1/CP1252.
        fixed = text.encode("latin1").decode("utf-8")
        return fixed
    except (UnicodeEncodeError, UnicodeDecodeError):
        return text


def addToDB(message: dict, type: MessageType, channel_id: int):
    global user_ids
    user_id = user_ids.get(message.get('sender_name'))
    timestamp = datetime.fromtimestamp(
        message.get('timestamp_ms') / 1000,
        tz=timezone.utc
    ).isoformat()

    content = fix_encoding(message.get('content'))
    message_id = None
    match type:
        case MessageType.MESSAGE:
            cur.execute('''
                INSERT INTO message(channel_id, user_id, content, type, timestamp) VALUES(
                    ?, ?, ?, ?, ?
                )
            ''', [channel_id, user_id, content, "MESSAGE", timestamp])
            message_id = cur.lastrowid
        case MessageType.SHARE:
            cur.execute('''
                INSERT INTO message(channel_id, user_id, type, timestamp) VALUES(
                    ?, ?, ?, ?
                )
            ''', [channel_id, user_id, "SHARE", timestamp])
            message_id = cur.lastrowid

            cur.execute('''
                INSERT INTO shared VALUES (
                    ?, ?, ?, ?
                )
                ''',[cur.lastrowid, message['share'].get('link'),
                 message['share'].get('original_content_owner'),
                 fix_encoding(message['share'].get('share_text'))])

        case MessageType.PHOTO:
            cur.execute('''
                INSERT INTO message(channel_id, user_id, content, type, timestamp) VALUES(
                    ?, ?, ?, ?, ?
                )
            ''', [channel_id, user_id, content, "PHOTO", timestamp])
            message_id = cur.lastrowid
            for photo in message.get('photos'):
                cur.execute('''
                    INSERT INTO photo VALUES(
                       ?, ?
                    )
                ''', [message_id, './'+'/'.join(photo.get('uri').split('/')[-3::])])

    reactions = message.get('reactions')
    if reactions:
        for reaction in reactions:
            cur.execute('''INSERT INTO reaction(message_id, user_id, reaction) VALUES(
                ?, ?, ?
            )''', [message_id, user_ids.get(reaction.get('actor')), fix_encoding(reaction.get('reaction'))])


def parseFile(file: str, channel_id: int):
    print(file)
    input = {}
    with open(file, 'r') as file:
        input = json.load(file)

    getUserIds(input.get('participants'))
    total = len(input.get('messages'))
    for i, message in enumerate(input.get('messages')):
        print(f"Message: {i}/{total}")
        message_content = message.get('content')
        if 'share' in message:
            addToDB(message, type=MessageType.SHARE, channel_id=channel_id)
        elif message_content == "Liked a message":
            continue
        elif 'photos' in message:
            addToDB(message, type=MessageType.PHOTO, channel_id = channel_id)
        else:
            addToDB(message, type=MessageType.MESSAGE, channel_id = channel_id)


def main():
    for folder in os.listdir():
        if not os.path.isdir(f'./{folder}'):
            continue

        channel_id = createChannel()
        has_messages = False
        
        for file in os.listdir(f'./{folder}'):
            if re.match(r'^message_.*',file):
                has_messages = True
                parseFile(f'./{folder}/{file}', channel_id)
        
        if not has_messages:
            removeChannel(channel_id)
    con.commit()
    con.close()


if __name__ == "__main__":
    createDB()
    main()
