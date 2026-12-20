<script setup lang="ts">
import axios from 'axios';
import { onMounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';

import ServerSideBar from '../components/ServerSideBar.vue';
import ChannelsSidebar from '../components/ChannelsSidebar.vue';
import Channel from '../components/Messages.vue';
import MemebersSidebar from '../components/MemebersSidebar.vue';
import TopBar from '../components/TopBar.vue';
import type { ServerChannels } from '../interfaces.ts';

const categories = ref<ServerChannels>({'categories': {}});
const members = ref<any[]>([]);
const route = useRoute()

async function fetch(){
    categories.value = (await axios.get(`http://localhost:8000/discord/server/${route.params.server_id}`)).data
    members.value = (await axios.get(`http://localhost:8000/discord/server/${route.params.server_id}/members`)).data.members
    console.log(categories.value)
    console.log({"members": members.value})
}

watch(() => route.params.server_id, async() => {
    await fetch()
})

onMounted(async() => {
    await fetch()
})
</script>

<template>
    <div class="page-container">
        <ServerSideBar/>
        <div style="display: flex; flex-direction: column; width: 100%;">
            <TopBar :channel_name="route.params.channel_id as string" :server_id="route.params.server_id as string"/>
            <div class="list-and-messages">
                <ChannelsSidebar
                    
                    :key="route.params.server_id as string"
                    :categories="categories"
                    :server_id="route.params.server_id as string"
                />
                <Channel
                    
                    :key="route.params.channel_id as string"
                    :channel="route.params.channel_id as string"
                />
                <MemebersSidebar
                    :key="route.params.server_id as string"
                    :members="members"
                />
            </div>
        </div>
    </div>
</template>

<style lang="css" scoped src="../styles/Server.css"/>