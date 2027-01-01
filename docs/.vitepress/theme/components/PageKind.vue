<script setup lang="ts">
// One line above every page: who it is for and how far to trust it.
import { computed } from 'vue'
import { useData } from 'vitepress'
import { useLang } from './useLang'
const { page } = useData()
const { l } = useLang()
// First match wins.
const kinds: [prefix: string, key: string, en: string, ru: string, noteEn: string, noteRu: string][] = [
  ['guide/', 'user', 'For users', 'Пользователям', 'the app is not out yet, this is how it is meant to work', 'приложение ещё не вышло, так оно должно работать'],
  ['project/', 'project', 'About the project', 'О проекте', 'where things stand and what was agreed', 'что сделано и о чём договорились'],
  ['dev/research/experiments', 'plan', 'Plan', 'План', 'not run yet', 'ещё не запускали'],
  ['dev/research/', 'research', 'Research', 'Исследование', 'from sources, we have not measured it ourselves', 'собрано по источникам, сами ещё не измеряли'],
  ['dev/adr/', 'decision', 'Decisions', 'Решения', 'what we chose and why', 'что выбрали и почему'],
  ['dev/stack', 'decision', 'Decisions', 'Решения', 'what we chose and why', 'что выбрали и почему'],
  ['dev/quality/', 'plan', 'Plan', 'План', 'how we will check it, mostly not running yet', 'как будем проверять, почти всё ещё впереди'],
  ['dev/release/', 'plan', 'Plan', 'План', 'what has to be ready before release', 'что должно быть готово к выпуску'],
  ['dev/architecture/', 'design', 'Design', 'Как задумано', 'there is no code yet', 'кода ещё нет'],
  ['dev/design/', 'design', 'Design', 'Как задумано', 'there is no code yet', 'кода ещё нет'],
  ['dev/privacy/', 'design', 'Design', 'Как задумано', 'there is no code yet', 'кода ещё нет'],
  ['dev/', 'start', 'For developers', 'Разработчикам', 'how to find your way and join in', 'как разобраться и подключиться к работе'],
]
const kind = computed(() => {
  const path = page.value.relativePath.replace(/^ru\//, '')
  return kinds.find(([p]) => path.startsWith(p))
})
</script>

<template>
  <p v-if="kind" class="ak-kind" :data-k="kind[1]"><b>{{ l(kind[2], kind[3]) }}</b> {{ l(kind[4], kind[5]) }}</p>
</template>
