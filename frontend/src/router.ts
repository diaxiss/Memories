import { createRouter, createWebHistory } from "vue-router";

import DiscordHome from "./Discord/pages/DiscordHome.vue";
import DiscordServer from "./Discord/pages/DiscordServer.vue";
import InstaHome from "./Instagram/pages/InstaHome.vue";
import SnapHome from "./Snapchat/pages/SnapHome.vue";
import { useFavicon } from "@vueuse/core";

const icon = useFavicon()

const routes = [
    // {path: '/', redirect: "/discord/channels/@me"},
    {path: '/discord/server/:server_id/:channel_id', component: DiscordServer, meta: {title: "Discord Archive", icon: "../public/discord.svg"}},
    {path: '/discord/channels/@me/',
        component: DiscordHome,
        children:[
            {path: ':channel_id', component: DiscordHome}
        ],
        meta: {title: "Discord Archive", icon: "../public/discord.svg"}
    },
    {path: '/instagram/', component: InstaHome, meta: {title: "Instagram Archive", icon: "../public/instagram.svg"}},
    {path: '/snapchat/', component: SnapHome, meta: {title: "Snapchat Archive", icon: "../public/snapchat.svg"}},
    {path: '/:pathMatch(.*)', redirect: "/"}
]

export const router = createRouter({
    history: createWebHistory(),
    routes: routes
})

router.beforeEach((to,from,next) => {
    document.title = to.meta?.title as string || "Memories";
    icon.value = to.meta?.icon as string
    next()
})
