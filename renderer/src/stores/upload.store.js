import { defineStore } from 'pinia';

export const useUploadStore = defineStore('upload', {
  state: () => ({
    activeUpload: null,
    recentUploads: [],
    isUploading: false,
    uploadError: null
  }),
  actions: {
    setActiveUpload(data) {
      this.activeUpload = data;
    },
    clearActiveUpload() {
      this.activeUpload = null;
    },
    setRecentUploads(list) {
      this.recentUploads = list;
    }
  }
});
