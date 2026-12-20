<script setup lang="ts">
import type { ServerChannels } from '../interfaces';
import Channel from './Channel.vue';

const props = defineProps<{
    categories: ServerChannels,
    server_id: string
}>()
</script>

<template>
    <div class="channels-sidebar">
        <div
            v-for="(category, category_id) in categories.categories"
            :key="category_id"
            class="category-container"
        >
            <p class="category-name">{{ category.name }}</p>
            <Channel :channels="category.channels" :server_id="props.server_id"/>
        </div>
    </div>
</template>

<style lang="css" scoped src="../styles/ChannelsSidebar.css"/>