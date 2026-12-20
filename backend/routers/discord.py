import json
import sqlite3
from pydantic import BaseModel
from fastapi import APIRouter

class SearchRequest(BaseModel):
    server_id: str = None
    channel_id: str = None
    author_id: str = None
    content: str = None
    date_before: str = None
    date_after: str = None
    attachment: bool = None

    limit: int = 50
    offset: int = 0

discordRouter = APIRouter()

@discordRouter.get('/discord/servers')
def get_servers():
    con = sqlite3.connect('./data/discord/database.db')
    cur = con.cursor()
    
    servers = cur.execute('''
        SELECT 
            s.id,
            s.name,
            s.icon_url,
            (SELECT c.id 
            FROM channels c
            WHERE c.server_id = s.id
            LIMIT 1) as first_channel
        FROM servers s
    ''').fetchall()

    for idx, server in enumerate(servers):

        servers[idx] = {
            'id': server[0],
            'name': server[1],
            'image': server[2],
            'first_channel': server[3]
        }

    return {'servers': servers}


@discordRouter.get('/discord/dms')
def get_dms():
    con = sqlite3.connect('./data/discord/database.db')
    cur = con.cursor()

    dms = cur.execute('''
        SELECT
            c.id,
            u.global_display_name,
            u.avatar_url
        FROM channels c
        LEFT JOIN channel_members cm
            ON c.id = cm.channel_id
        LEFT JOIN users u
            ON cm.user_id = u.id
        WHERE c.server_id is NULL AND u.is_bot = 0 AND u.name = c.name
    ''').fetchall()

    for idx, dm in enumerate(dms):
        dms[idx] = {
            'id': dm[0],
            'name': dm[1],
            'image': dm[2]
        }
    
    return {'dms': dms}


@discordRouter.get('/discord/server/{id}')
def get_channels(id: str):
    con = sqlite3.connect('./data/discord/database.db')
    cur = con.cursor()

    channels = cur.execute('''
        SELECT
            cat.id AS category_id,
            cat.name AS name,
            c.id,
            c.name,
            c.topic,
            c.type
        FROM channels c
        JOIN categories cat
            ON c.category_id = cat.id
        WHERE c.server_id = ?
        ORDER BY cat.id
    ''',[id]).fetchall()

    result = {}

    for channel in channels:

        category_id = channel[0]

        if category_id not in result:
            result[category_id] = {
                'name': channel[1],
                'channels': []    
            }
        
        result[category_id]['channels'].append({
            'id': channel[2],
            'name': channel[3],
            'topic': channel[4],
            'type': channel[5]
        })

    return {'categories': result}


@discordRouter.get('/discord/server/{id}/members')
def get_members(id:str):
    con = sqlite3.connect('./data/discord/database.db')
    cur = con.cursor()

    members = cur.execute('''
        SELECT
            u.global_display_name,
            sm.nickname,
            u.avatar_url,
            u.id
        FROM servers s
        LEFT JOIN server_members sm
            ON s.id = sm.server_id 
        LEFT JOIN users u
            ON sm.user_id = u.id
        WHERE s.id = ? AND u.is_bot = 0
        GROUP BY u.id
    ''', [id]).fetchall()

    for idx, member in enumerate(members):
        members[idx] = {
            'display_name':  member[0] if member[1] is None else member[1],
            'image': member[2] 
        }
    
    return {'members': members}


@discordRouter.get('/discord/channel/{id}')
def get_channel_messages(id: str, offset: int = 0):
    con = sqlite3.connect('./data/discord/database.db')
    cur = con.cursor()


    messages = cur.execute('''
        SELECT
            m.id as id,
            m.author_id as author,
            u.name as name,
            u.global_display_name as nickname,
            u.avatar_url as avatar_url,
            u.is_bot as is_bot,
            m.content as content,
            m.type as type,
            m.is_pinned as is_pinned,
            m.created_at as created_at,
            m.edited_at as edited_at,
            m.parent_message_id as parent_message_id
        FROM messages m
        JOIN users u
            ON m.author_id = u.id
        WHERE m.channel_id = ?
        ORDER BY m.created_at DESC
        LIMIT 20
        OFFSET ?
    ''', [id, offset]).fetchall()

    result = []
    for row in messages:
        message_id = row[0]

        attachments = cur.execute('''
            SELECT url, file_name, size_bytes
            FROM attachments
            WHERE message_id = ?
        ''', [message_id]).fetchall()

        reactions = cur.execute('''
            SELECT
                emoji,
                json_group_array(users.global_display_name) AS users
            FROM reactions
            LEFT JOIN users ON user_id = users.id
            WHERE message_id = ?
            GROUP BY emoji
        ''', [message_id]).fetchall()

        mentions = cur.execute('''
            SELECT mentioned_user_id
            FROM mentions
            WHERE message_id = ?
        ''', [message_id]).fetchall()

        embeds = cur.execute('''
            SELECT url
            FROM embeds
            WHERE message_id = ?
        ''', [message_id]).fetchall()

        result.append({
            'id': row[0],
            'author':{
                'id': row[1],
                'name': row[2],
                'nickname': row[3],
                'avatar_url': row[4],
                'is_bot': row[5]
            },
            'content': row[6],
            'type': row[7],
            'is_pinned': row[8],
            'created_at': row[9],
            'edited_at': row[10],
            'parent_message_id': row[11],

            'attachments': [{
                'url': a[0],
                'file_name': a[1],
                'size_bytes': a[2]
            } for a in attachments],

            'reactions': [{
                'emoji': r[0],
                'users': json.loads(r[1])
            } for r in reactions],

            'mentions': [{
                'mentioned_user_id': m[0]
            } for m in mentions],

            'embeds': [{
                'url': e[0]
            } for e in embeds]

        })
    return {'messages': result}


@discordRouter.post('/discord/search')
def search_messages(request: SearchRequest):
    con = sqlite3.connect('./data/discord/database.db')
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    conditions = []
    params = []

    if request.server_id is not None:
        conditions.append('c.server_id = ?')
        params.append(request.server_id)

    if request.channel_id is not None:
        conditions.append('m.channel_id = ?')
        params.append(request.channel_id)

    if request.author_id is not None:
        conditions.append('m.author_id = ?')
        params.append(request.author_id)

    if request.content is not None:
        conditions.append('m.content LIKE ?')
        params.append(f'%{request.content}%')

    if request.date_before is not None:
        conditions.append('m.created_at <= ?')
        params.append(request.date_before)

    if request.date_after is not None:
        conditions.append('m.created_at >= ?')
        params.append(request.date_after)

    if request.attachment is not None:
        if request.attachment:
            conditions.append('EXISTS (SELECT 1 FROM attachments a WHERE a.message_id = m.id)')
        else:
            conditions.append('NOT EXISTS (SELECT 1 FROM attachments a WHERE a.message_id = m.id)')

    limit = max(1, min(request.limit, 100))
    offset = max(0, request.offset)

    query = '''
        SELECT
            m.id AS id,
            m.author_id AS author,
            u.global_display_name AS author_name,
            u.avatar_url,
            c.name AS channel_name
            m.content AS content,
            m.created_at AS created_at
        FROM messages m
        JOIN channels c
            ON m.channel_id = c.id
        JOIN users u ON m.author_id = u.id
    '''

    if conditions:
        query += ' WHERE ' + ' AND '.join(conditions)

    query += '''
        ORDER BY m.created_at DESC, m.id DESC
        LIMIT ? OFFSET ?
    '''

    params.extend([limit, offset])

    results = cur.execute(query, params).fetchall()

    con.close()

    return {
        'messages': [dict(row) for row in results],
        'pagination': {
            'limit': limit,
            'offset': offset,
            'returned': len(results),
            'has_more': len(results) == limit
        }
    }
