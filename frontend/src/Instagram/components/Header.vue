<script setup lang="ts">
import axios from 'axios';
import { filters } from '../interfaces';
import type { Message } from '../interfaces';

const props = defineProps<{
    channel_id: number
}>()

const emits = defineEmits<{
    (e: 'search', data: Message[]): void,
    (e: 'reset'): void
}>()

const api = import.meta.env.VITE_API_URL

async function sendFilter(){
    const res = (await axios.post(`${api}/insta/search`,
        {
            'type': filters.value.type,
            'sort': filters.value.sort,
            'fromDate': filters.value.fromDate,
            'toDate': filters.value.toDate,
            'channel_id': props.channel_id,
        })).data.data
    emits('search', res)
}

</script>

<template>
    <div class="header">
        <form @submit.prevent="sendFilter" class="search-form">

            <button class="custom-button" @click="$emit('reset')">Reset</button>

            <select class="custom-button" v-model="filters.type">
                <option :value="null">All</option>
                <option value="SHARE">SHARE</option>
                <option value="PHOTO">PHOTO</option>
                <option value="MESSAGE">MESSAGE</option>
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