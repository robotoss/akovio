<script setup lang="ts">
// The road from research to release. Statuses come from tasks.json.
import tasks from '../../../data/tasks.json'
import sprints from '../../../data/sprints.json'
import { useLang } from './useLang'
const { l, t } = useLang()
const done = (id: string) => tasks.filter((x) => x.sprint === id).every((x) => x.status === 'DONE')
const now = sprints.find((s) => !done(s.id))?.id
const stages = [
  { en: 'Decide', ru: 'Решить, на чём строить', steps: [0, 1, 2] },
  { en: 'Build for iPhone', ru: 'Сделать для iPhone', steps: [3, 4, 5] },
  { en: 'Android, history, reliability', ru: 'Android, история, надёжность', steps: [6, 7, 8] },
  { en: 'Release', ru: 'Выпустить', steps: [9, 10] },
]
</script>

<template>
  <figure class="ak-steps">
    <ol>
      <li v-for="(g, i) in stages" :key="i">
        <strong>{{ l(g.en, g.ru) }}</strong>
        <ol>
          <li v-for="n in g.steps" :key="n" :data-now="sprints[n].id === now || undefined" :data-done="done(sprints[n].id) || undefined">
            <b>{{ n }}</b><span>{{ t(sprints[n].title) }}<em v-if="sprints[n].id === now">{{ l('we are here', 'мы здесь') }}</em></span>
          </li>
        </ol>
      </li>
    </ol>
  </figure>
</template>
