<template>
  <div class="app">
    <header class="navbar">
      <div class="navbar-inner">
        <span class="navbar-title">CrawlerKit</span>
        <span class="navbar-subtitle">爬虫合集平台</span>
      </div>
    </header>
    <main class="main-content">
      <CrawlerSelector />
    </main>
  </div>
</template>

<script setup lang="ts">
import CrawlerSelector from './components/CrawlerSelector.vue'
</script>

<style>
*, *::before, *::after {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: #f5f6fa;
  color: #222;
  min-height: 100vh;
}

#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}
</style>

<style scoped>
.app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.navbar {
  background: #1a1a2e;
  color: #fff;
  padding: 0 1.5rem;
  height: 56px;
  display: flex;
  align-items: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.navbar-inner {
  display: flex;
  align-items: baseline;
  gap: 0.75rem;
}

.navbar-title {
  font-size: 1.4rem;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.navbar-subtitle {
  font-size: 0.85rem;
  color: #a0aec0;
}

.main-content {
  flex: 1;
  padding: 2rem 1.5rem;
  max-width: 960px;
  width: 100%;
  margin: 0 auto;
}

@media (max-width: 600px) {
  .main-content {
    padding: 1rem 0.75rem;
  }
}
</style>
