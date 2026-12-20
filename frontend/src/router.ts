import { createRouter, createWebHistory } from "vue-router";

import DiscordHome from "./Discord/pages/DiscordHome.vue";
import DiscordServer from "./Discord/pages/DiscordServer.vue";
import InstaHome from "./Instagram/pages/InstaHome.vue";
import SnapHome from "./Snapchat/pages/SnapHome.vue";

const routes = [
    {path: '/', redirect: "/discord/channels/@me"},
    {path: '/discord/server/:server_id/:channel_id', component: DiscordServer},
    {path: '/discord/channels/@me/',
        component: DiscordHome,
        children:[
            {path: ':channel_id', component: DiscordHome}
        ]
    },
    {path: '/instagram/', component: InstaHome},
    {path: '/snapchat/', component: SnapHome},
    {path: '/:pathMatch(.*)', redirect: "/"}
]

export const router = createRouter({
    history: createWebHistory(),
    routes: routes
})