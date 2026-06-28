import { defineStore } from 'pinia';

export const useAppStore = defineStore('app', {
  state: () => ({
    enginePort: null,
    isConnected: false,
    locale: 'en',
    theme: 'dark'
  }),
  actions: {
    setEnginePort(port) {
      this.enginePort = port;
      this.isConnected = true;
    },
    setLocale(locale) {
      this.locale = locale;
    }
  }
});
