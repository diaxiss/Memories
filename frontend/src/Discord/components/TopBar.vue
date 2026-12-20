<script setup lang="ts">


const props = defineProps<{
    channel_name: String
    server_id: String
}>()
</script>

<template>
    <div class="top-bar">
        <div class="top-container">
            <p>#</p>
            <p>{{ channel_name }}</p>
        </div>
        <div class="top-container">
            <p>PIN</p>
        </div>
    </div>
</template>

<style lang="css">
.top-bar{
    display:flex;
    justify-content: space-between;
}
.top-container{
    display: flex;
}
</style>