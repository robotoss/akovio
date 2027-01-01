<script setup lang="ts">
import tasks from '../../../data/tasks.json'
import sprints from '../../../data/sprints.json'
import metrics from '../../../data/metrics.json'
import questions from '../../../data/questions.json'
import { useLang } from './useLang'

const { l, t } = useLang()
// Counts only: the project deliberately shows no "percent complete".
const count = (s: string) => tasks.filter((x) => x.status === s).length
const current = sprints.find((s) => tasks.some((x) => x.sprint === s.id && x.status !== 'DONE'))
const measured = metrics.filter((m) => m.measured !== null).length
const open = questions.filter((q) => q.status === 'open').length
</script>

<template>
  <table>
    <tbody>
      <tr v-if="current"><td>{{ l('Current step', 'Текущий шаг') }}</td><td><strong>{{ current.id }} · {{ t(current.title) }}</strong></td></tr>
      <tr v-if="current"><td>{{ l('Finished when', 'Готов, когда') }}</td><td>{{ t(current.exit) }}</td></tr>
      <tr><td>{{ l('Tasks done', 'Задач готово') }}</td><td>{{ count('DONE') }} {{ l('of', 'из') }} {{ tasks.length }}</td></tr>
      <tr><td>{{ l('In progress', 'В работе') }}</td><td>{{ count('IN_PROGRESS') }}</td></tr>
      <tr><td>{{ l('Blocked', 'Заблокировано') }}</td><td>{{ count('BLOCKED') }}</td></tr>
      <tr><td>{{ l('Product metrics measured', 'Измерено показателей') }}</td><td>{{ measured }} {{ l('of', 'из') }} {{ metrics.length }}</td></tr>
      <tr><td>{{ l('Open questions', 'Открытых вопросов') }}</td><td>{{ open }}</td></tr>
    </tbody>
  </table>
</template>
