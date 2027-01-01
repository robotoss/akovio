<script setup lang="ts">
import { computed, ref } from 'vue'
import { withBase } from 'vitepress'
import tasks from '../../../data/tasks.json'
import sprints from '../../../data/sprints.json'
import metrics from '../../../data/metrics.json'
import decisions from '../../../data/decisions.json'
import questions from '../../../data/questions.json'
import risks from '../../../data/risks.json'
import requirements from '../../../data/requirements.json'
import { statusName, useLang } from './useLang'

type Kind = 'sprints' | 'tasks' | 'metrics' | 'decisions' | 'questions' | 'risks' | 'requirements'
type Cell = { text: string; status?: string; href?: string }
const props = defineProps<{ of: Kind; sprint?: string }>()
const { t, l, ru } = useLang()

const sprint = ref(props.sprint ?? '')
const status = ref('')
const statuses = [...new Set(tasks.map((x) => x.status))]

const c = (text: string): Cell => ({ text })
const st = (s: string): Cell => ({ text: t(statusName(s)), status: s })

const adrLink: Record<string, string> = {
  '0001': '0001-repository-layout', '0002': '0002-hedged-output', '0003': '0003-size-budget',
  '0004': '0004-turn-based-conversation', '0005': '0005-honest-accuracy', '0006': '0006-shared-core',
  '0007': '0007-clause-speech', '0008': '0008-language-packs',
}
const adr = (id: string | null): Cell =>
  id ? { text: `ADR ${id}`, href: withBase(`${ru.value ? '/ru' : ''}/dev/adr/${adrLink[id]}`) } : c('—')

const page = (path: string): Cell => ({ text: l('Open', 'Открыть'), href: withBase((ru.value ? '/ru' : '') + path) })

const sprintStatus = (id: string) => {
  const own = tasks.filter((x) => x.sprint === id)
  if (own.every((x) => x.status === 'DONE')) return 'DONE'
  if (own.some((x) => x.status === 'BLOCKED')) return 'BLOCKED'
  return own.some((x) => x.status !== 'TODO') ? 'IN_PROGRESS' : 'TODO'
}

const table = computed<{ head: string[]; rows: Cell[][] }>(() => {
  switch (props.of) {
    case 'sprints': return {
      head: ['ID', l('Step', 'Шаг'), l('Finished when', 'Готов, когда'), l('If it fails', 'Если не вышло'), l('Status', 'Статус')],
      rows: sprints.map((s) => [c(s.id), c(t(s.title)), c(t(s.exit)), c(t(s.rework)), st(sprintStatus(s.id))]),
    }
    case 'tasks': return {
      head: ['ID', l('Task', 'Задача'), l('Priority', 'Приоритет'), l('Requirements', 'Требования'), l('Waits for', 'Ждёт'), l('Status', 'Статус')],
      rows: tasks
        .filter((x) => (!sprint.value || x.sprint === sprint.value) && (!status.value || x.status === status.value))
        .map((x) => [c(x.id), c(t(x.title)), c(x.priority), c(x.requirements.join(', ')), c(x.dependsOn.join(', ') || '—'), st(x.status)]),
    }
    case 'metrics': return {
      head: [l('Metric', 'Метрика'), l('Target', 'Цель'), l('Measured', 'Измерено'), l('Details', 'Подробнее')],
      rows: metrics.map((m) => [c(t(m.title)), c(t(m.target)), m.measured === null ? st('NOT_RUN') : c(`${m.measured} (${m.device})`), page(m.page)]),
    }
    case 'decisions': return {
      head: ['ID', l('Topic', 'Тема'), l('Decision', 'Решение'), l('Date', 'Дата'), 'ADR'],
      rows: decisions.map((d) => [c(d.id), c(t(d.title)), c(t(d.decision)), c(d.date), adr(d.adr)]),
    }
    case 'questions': return {
      head: ['ID', l('Question', 'Вопрос'), l('Recommendation', 'Рекомендация'), l('Needed by', 'Нужно к'), l('Status', 'Статус')],
      rows: questions.filter((q) => !props.sprint || (q.neededBy === props.sprint && q.status === 'open')).map((q) => [c(q.id), c(t(q.question)), c(t(q.recommendation)), c(q.neededBy), st(q.status)]),
    }
    case 'risks': return {
      head: ['ID', l('Risk', 'Риск'), l('Level', 'Уровень'), l('Response', 'Что делаем'), l('Status', 'Статус')],
      rows: risks.map((r) => [c(r.id), c(t(r.risk)), st(r.level), c(t(r.response)), st(r.status)]),
    }
    case 'requirements': return {
      head: ['ID', l('Requirement', 'Требование'), l('Priority', 'Приоритет'), l('Details', 'Подробнее'), l('Tasks', 'Задачи')],
      rows: requirements.map((r) => [c(r.id), c(t(r.title)), c(r.priority), page(r.page), c(tasks.filter((x) => x.requirements.includes(r.id)).map((x) => x.id).join(', '))]),
    }
  }
})
</script>

<template>
  <div v-if="of === 'tasks' && !props.sprint" class="ak-filter">
    <label>{{ l('Step', 'Шаг') }}
      <select v-model="sprint"><option value="">{{ l('All', 'Все') }}</option><option v-for="s in sprints" :key="s.id" :value="s.id">{{ s.id }} · {{ t(s.title) }}</option></select>
    </label>
    <label>{{ l('Status', 'Статус') }}
      <select v-model="status"><option value="">{{ l('All', 'Все') }}</option><option v-for="s in statuses" :key="s" :value="s">{{ t(statusName(s)) }}</option></select>
    </label>
  </div>
  <table>
    <thead><tr><th v-for="h in table.head" :key="h">{{ h }}</th></tr></thead>
    <tbody>
      <tr v-for="(row, i) in table.rows" :key="i">
        <td v-for="(cell, j) in row" :key="j">
          <a v-if="cell.href" :href="cell.href">{{ cell.text }}</a>
          <span v-else-if="cell.status" class="ak-status" :data-s="cell.status">{{ cell.text }}</span>
          <template v-else>{{ cell.text }}</template>
        </td>
      </tr>
    </tbody>
  </table>
</template>
