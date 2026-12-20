<script setup lang="ts">
import type { Channels } from '../interfaces';
import { useRoute } from 'vue-router';

const route = useRoute()

const props = defineProps<{
    channels: Channels[]
    server_id: string
}>()
</script>

<template>
    <RouterLink
        v-for="channel in channels"
        class="channel-container"
        :to="`/discord/server/${props.server_id}/${channel.id}`"
    >
        <div class="name-container"
            :class="{selected: route.params.channel_id === channel.id}"
            :title="`# ${channel.name}`">
            <p class="channel-icon">{{ channel.type === 'text' ? "#" : ''}}</p>
            <p class="channel-name">{{ channel.name }}</p>
        </div>
    </RouterLink>
</template>

<style lang="css" scoped src="../styles/ChannelsSidebar.css"/>