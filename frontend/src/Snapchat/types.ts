import { ref } from "vue";

export interface Filetype{
    filename: string,
    timestamp: string,
    type?: string,
}

export const filters = ref({
    type: null,
    sort: 'date_desc',
    fromDate: null,
    toDate: null
})