<script setup lang="ts">
import { onMounted, onUnmounted } from 'vue';

const API_URL = import.meta.env.VITE_API_URL

const props = defineProps<{
    imageSource: string | null
}>()

const emit = defineEmits<{
    (e: 'close'): void
}>()

function closeOnEscape(event: KeyboardEvent) {
    if (event.key === "Escape") {
        emit("close")
    }
}

function handleBackgroundClick(event: MouseEvent) {

    if (event.target === event.currentTarget) {
        emit("close")
    }
}

onMounted(() => {
    window.addEventListener("keydown", closeOnEscape)
})

onUnmounted(() => {
    window.removeEventListener("keydown", closeOnEscape)
})
</script>

<template>
    <div class="fullscreen-image-container"
        v-if="props.imageSource !== null"
        @click="handleBackgroundClick">
        <img :src="`${API_URL}/snap/data/${props.imageSource}`" class="fullscreen-image"/>
    </div>
</template>

<style lang="css" scoped src="../styles/FullscreenImage.css"/>