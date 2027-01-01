<script setup lang="ts">
import { useLang } from './useLang'
const { l } = useLang()
</script>

<template>
  <div class="warning custom-block">
    <p class="custom-block-title">{{ l('The app is not available yet', 'Приложение ещё не вышло') }}</p>
    <p>{{ l('This is how we want it to work. Some details may change after testing.', 'Мы описываем, каким хотим его сделать. После тестов что-то может измениться.') }}</p>
  </div>
</template>
