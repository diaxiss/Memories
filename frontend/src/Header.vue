<script setup lang="ts">
</script>

<template>
    <div class="page-header">
        <h1 class="page-title">Memories</h1>
        <nav class="nav-links">
            <router-link to="/discord/channels/@me">Discord</router-link>
            <router-link to="/instagram">Instagram</router-link>
            <router-link to="/snapchat">Snapchat</router-link>
        </nav>
    </div>
</template>

<style lang="css" scoped>
.page-header{
    display: flex;
    justify-content: space-between;
    align-items: center;
    height: 5%;
    min-height: 100px;
    background-color: var(--header-background);
}
.page-title{
    margin-left: 5%;
}
.nav-links{
    display: flex;
    gap: 20px;
    margin-right: 20rem;
}
</style>