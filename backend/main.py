from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from routers.discord import discordRouter
from routers.instagram import instaRouter
from routers.snapchat import snapRouter

app = FastAPI()

app.mount(
    '/discord/data/media',
    StaticFiles(directory="data/discord/media"),
    name="discord_media"
)
app.mount(
    '/discord/data/guild_icons',
    StaticFiles(directory="data/discord/guild_icons"),
    name="discord_guild-icons"
)
app.mount(
    '/discord/data/avatars',
    StaticFiles(directory="data/discord/avatars"),
    name="discord_avatars"
)

app.mount(
    '/insta/images/klaud',
    StaticFiles(directory="data/instagram/klaud_1166381845010231/photos"),
    name="insta_klaud")

app.mount(
    '/insta/images/klaudpng',
    StaticFiles(directory="data/instagram/klaudpng_1189972865984462"),
    name="insta_klaudpng")

app.mount(
    '/snap/data', 
    StaticFiles(directory="data/snapchat/files"),
    name="snapchat")


# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(discordRouter)
app.include_router(instaRouter)
app.include_router(snapRouter)