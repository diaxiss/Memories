<script setup lang="ts">
import { onMounted, ref } from 'vue';
import type { Filetype } from '../types.ts';
import { filters } from '../types.ts';
import Header from '../components/Header.vue';
import FullscreenImage from '../components/FullscreenImage.vue';
import axios from 'axios';

const chatContainer = ref<HTMLElement | null>(null)
const data = ref<Filetype[]>([])
const limit = ref(20)
const offset = ref(0)
const loading = ref(false)
const allLoaded = ref(false)
const queried = ref(false)
const imageSource = ref<string | null>(null);
const API_URL = import.meta.env.VITE_API_URL

function formatDate(timestamp: string) {
    const date = new Date(timestamp);

    const day = String(date.getDate()).padStart(2, "0");
    const month = String(date.getMonth() + 1).padStart(2, "0");
    const year = date.getFullYear();

    const hours = String(date.getHours()).padStart(2, "0");
    const minutes = String(date.getMinutes()).padStart(2, "0");
    const seconds = String(date.getSeconds()).padStart(2, "0");

    return `${day}/${month}/${year} ${hours}:${minutes}:${seconds}`;
}

async function loadMore(){
    if (loading.value) return

    loading.value = true

    offset.value += limit.value

    let new_data;
    if (queried.value){
        new_data = (await axios.get(`${API_URL}/snap/search`, 
                {params: {
                    ...filters.value,
                    limit: limit.value,
                    offset: offset.value
                }})).data.data
    }else{
        new_data = (await axios.get(`${API_URL}/snap/all`, {params: {limit: limit.value, offset: offset.value}})).data.data
    }
    if (new_data.length === 0){
        allLoaded.value = true
        loading.value = false
        return
    }

    data.value = [...data.value, ...new_data]

    loading.value = false

}

function handleScroll() {
    if (allLoaded.value) return;
    const container = chatContainer.value;
    if (!container) return;

    const atTop =
        Math.abs(container.scrollTop) >=
        container.scrollHeight - container.clientHeight - 25;

    if (atTop) {
        console.log(
            container.scrollHeight,
            container.scrollTop,
            container.clientHeight
        )
        loadMore();
    }
}

function handleSearch(new_data: Filetype[]){
    queried.value = true;
    allLoaded.value = false
    if (chatContainer && chatContainer.value?.scrollHeight){
        chatContainer.value.scrollTop = 0
    }
    data.value = new_data;
    
}

async function handleReset(){
    allLoaded.value = false
    if (queried.value){
        filters.value = {type: null, sort: "date_desc", fromDate: null, toDate: null}
        data.value = (await axios.get(`${API_URL}/snap/all`, {params: {limit: limit.value, offset: 0}})).data.data
    }
    queried.value = false
    if (chatContainer && chatContainer.value?.scrollHeight){
        chatContainer.value.scrollTop = 0
    }
}

function changeImageSource(name: string){
    imageSource.value = name
    console.log(name)
}

onMounted(async() => {
    loading.value = true
    data.value = (await axios.get(`${API_URL}/snap/all`, {params: {limit: limit.value, offset: offset.value}})).data.data
    console.log(data.value)
    loading.value = false
})

</script>

<template>
    <div class="page-container">
        <FullscreenImage :image-source="imageSource" @close="imageSource=null"/>
        <Header @submit="handleSearch" @reset="handleReset"/>
        <section ref="chatContainer" class="chat-container" @scroll="handleScroll">
            <div v-for="item in data" :key="item.filename" class="item-container">
                <div>
                    <img
                        v-if="item.type === 'image'"
                        :src="`${API_URL}/snap/data/${item.filename}`"
                        loading="lazy"
                        @click="changeImageSource(item.filename)"/>
                    <audio v-else-if="item.type === 'audio'" controls>
                        <source :src="`${API_URL}/snap/data/${item.filename}`"/>
                    </audio>
                    <video v-else-if="item.type === 'video'" controls>
                        <source :src="`${API_URL}/snap/data/${item.filename}`" type="video/mp4" codecs="hvec"/>
                    </video>
                    <p class="image-date">{{ formatDate(item.timestamp) }}</p>
                </div>
            </div>
        </section>
    </div>
</template>

<style lang="css" scoped src="../styles/Home.css"/>