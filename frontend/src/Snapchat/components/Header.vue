<script setup lang="ts">
import { ref } from 'vue';
import { filters } from '../types';
import type { Filetype } from '../types';
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL

const menuOpen = ref(false);

const emits = defineEmits<{
    (e: 'submit', data: Filetype[]): void
    (e: 'reset'): void
}>();

async function sendFilter(){
    const data = (await axios.get(`${API_URL}/snap/search`, {params: {limit: 20, offset: 0, ...filters.value}})).data.data
    emits('submit', data)
    menuOpen.value = false;
}

</script>

<template>

    <div class="header">

        <h1 class="title">Memories</h1>

        <button  class="custom-button hamburger" @click="menuOpen = !menuOpen">
        ☰
        </button>

        <form @submit.prevent="sendFilter" class="search-form" :class="{ open: menuOpen }">

            <button class="custom-button" @click="menuOpen = false; $emit('reset')">Reset</button>

            <select class="custom-button" v-model="filters.type">
                <option :value="null">All</option>
                <option value="image">Images</option>
                <option value="video">Videos</option>
                <option value="audio">Audio</option>
            </select>

            <select class="custom-button" v-model="filters.sort">
                <option value="date_desc">Newest</option>
                <option value="date_asc">Oldest</option>
            </select>
            <div class="date-container">
                <input class="custom-button" type="date" v-model.nullable="filters.fromDate"/>
                <input class="custom-button" type="date" v-model.nullable="filters.toDate"/>
            </div>
            <button class="custom-button" type="submit">Search</button> 
        </form>

    </div>

</template>

<style lang="css" scoped src="../styles/Header.css"/>