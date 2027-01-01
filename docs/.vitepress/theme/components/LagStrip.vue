<script setup lang="ts">
// Why the translation is a little late: the same phrases on two tracks.
import { useLang } from './useLang'
const { l } = useLang()
const phrases = [
  ['The train is late', 'Поезд опаздывает'],
  ['so we leave at six', 'поэтому едем в шесть'],
  ['from platform two', 'со второго пути'],
] as const
</script>

<template>
  <figure class="ak-lag">
    <div class="ak-lag-row"><b>{{ l('They say', 'Человек говорит') }}</b><ol><li v-for="(p, i) in phrases" :key="i">{{ i + 1 }}</li></ol></div>
    <div class="ak-lag-row ak-lag-you"><b>{{ l('You hear', 'Вы слышите') }}</b><ol><li v-for="(p, i) in phrases" :key="i">{{ i + 1 }}. {{ l(p[0], p[1]) }}</li></ol></div>
    <figcaption>{{ l('The translation comes in parts, one step behind the speaker', 'Перевод звучит по частям, на шаг позади говорящего') }}</figcaption>
  </figure>
</template>
