<script setup lang="ts">
import { onMounted, ref, useTemplateRef } from 'vue';
import { filters } from '../interfaces.ts';
import Header from '../components/Header.vue';
import type { Message } from '../interfaces.ts';
import axios from 'axios';

const messages = ref<Message[]>([]);
const main_container = useTemplateRef('main_container')
const loading = ref(false);
const offset = ref(0);
const limit = ref(25);
const queried = ref(false)
const allLoaded = ref(false)

const api = import.meta.env.VITE_API_URL

async function loadMore(){
    if (loading.value) return

    loading.value = true

    offset.value += limit.value

    let new_data;
    if (queried.value){
        new_data = (await axios.post(`${api}/insta/search`, {
            type: filters.value.type,
            sort: filters.value.sort,
            fromDate: filters.value.fromDate,
            toDate: filters.value.toDate,
            limit: limit.value,
            offset: offset.value,
            channel_id: 1
        })).data.data
        console.log(new_data)
    }else{
        new_data = (await axios.get(`${api}/insta/channel/1`,
            {params: {
                limit: limit.value,
                offset: offset.value}
            })).data.data
    }
    if (new_data.length === 0){
        allLoaded.value = true
        loading.value = false
        return
    }

    messages.value = [...messages.value, ...new_data]

    loading.value = false

}

function handleScroll() {
    if (allLoaded.value) return;
    const container = main_container.value;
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
    console.log(container.scrollTop, container.scrollHeight - container.clientHeight - 25)
}

function handleSearch(data: Message[]){
    messages.value = data
    offset.value = 0
    queried.value = true
}

async function handleReset(){
    messages.value = (await axios.get(`${api}/insta/channel/1`,{params: {'limit': limit.value, 'offset': offset.value}})).data.data
    filters.value = {
        type: null,
        sort: 'date_desc',
        fromDate: null,
        toDate: null
    }
    offset.value = 0
    queried.value = false

}

onMounted(async() => {
    messages.value = (await axios.get(`${api}/insta/channel/1`,{params: {'limit': limit.value, 'offset': offset.value}})).data.data
    console.log(messages.value[0])
})

</script>

<template>
    <Header class="header" :channel_id="1" @search="handleSearch" @reset="handleReset"/>
    <div
        @scroll="handleScroll"
        class="messages-container"
        ref="main_container"
        :class="{normal: filters.sort === 'date_asc'}">
        <div v-for="message in messages" class="message-container"
            :class="{
                self: message.author === 'Josip Cukrov',
                'has-reactions': message.reactions.length > 0
        }">
            <p v-if="message.type === 'MESSAGE'" class="message-content">{{ message.content }}</p>
            <ul class="image-container-root" v-else-if="message.type === 'PHOTO'">
                <li
                    v-for="(photo, index) in message.photos"
                    class="image-container"
                    :style="{ '--index': index}">
                    <img 
                        class="message-image"
                        :src="`${api}/insta/images/klaud/${photo.path.split('/').slice(-1)[0]}`"/>
                </li>
            </ul>
            <div v-else-if="message.type === 'SHARE'">
                <iframe :src="`${message.shared!.url}embed/`"></iframe>
            </div>
            <div v-for="reaction in message.reactions" class="reaction-container">
                <p>{{ reaction.reaction }}</p>
            </div>
        </div>
    </div>
</template>

<style lang="css" scoped src="../styles/Home.css"/>