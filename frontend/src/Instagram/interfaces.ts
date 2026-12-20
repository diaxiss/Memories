import { ref } from "vue"

interface Shared{
    author: string | null
    description: string | null
    url: string
}

interface Photos{
    path: string
}

interface Reactions{
    author: string
    reaction: string
}

export interface Message{
    id: number
    author: string
    type: "SHARE" | "MESSAGE" | "PHOTO"
    content: string | null
    timestamp: string
    reactions: Reactions[]
    photos?: Photos[]
    shared?: Shared
}

export const filters = ref({
    type: null,
    sort: 'date_desc',
    fromDate: null,
    toDate: null
})