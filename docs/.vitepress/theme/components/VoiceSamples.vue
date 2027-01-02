<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue'
import { withBase } from 'vitepress'
import data from '../../../data/voices.json'
import { useLang } from './useLang'

type Lang = 'ru' | 'en' | 'el' | 'es'
const props = defineProps<{ lang: Lang }>()
const { l } = useLang()
const voices = computed(() => data.voices.filter((v) => v.lang === props.lang))
const playing = ref('')
const failed = ref('')
let audio: HTMLAudioElement | undefined

const stop = () => { audio?.pause(); playing.value = '' }
function play(voice: string, phrase: string) {
  const key = `${voice}-${phrase}`
  if (playing.value === key) return stop()
  // One sound at a time on the whole page.
  window.dispatchEvent(new Event('ak-voice'))
  audio ??= new Audio()
  audio.onended = () => { playing.value = '' }
  audio.src = withBase(`/voices/${props.lang}/${key}.mp3`)
  playing.value = key
  failed.value = ''
  audio.play().catch((e) => { if (e.name !== 'AbortError') { playing.value = ''; failed.value = key } })
}
if (typeof window !== 'undefined') {
  window.addEventListener('ak-voice', stop)
  onBeforeUnmount(() => { stop(); window.removeEventListener('ak-voice', stop) })
}
</script>

<template>
  <div class="ak-voices">
    <ol>
      <li v-for="p in data.phrases" :key="p.id" :lang="lang">{{ p[lang] }}</li>
    </ol>
    <ul>
      <li v-for="v in voices" :key="v.id">
        <div>
          <strong>{{ v.engine }}, {{ l(v.name.en, v.name.ru) }}</strong>
          <span>{{ v.gender === 'f' ? l('female', 'женский') : l('male', 'мужской') }} · {{ v.rating ? l(`rated ${v.rating} of 5`, `оценка ${v.rating} из 5`) : l('not rated', 'без оценки') }}<template v-if="v.note">, {{ l(v.note.en, v.note.ru) }}</template></span>
          <span><a :href="v.url" target="_blank" rel="noreferrer">{{ v.credit }}</a> · {{ v.license }}</span>
          <span v-if="failed.startsWith(`${v.id}-`)" role="alert">{{ l('The sample did not load', 'Пример не загрузился') }}</span>
        </div>
        <div class="ak-voices-play">
          <button v-for="(p, i) in data.phrases" :key="p.id" type="button" :aria-pressed="playing === `${v.id}-${p.id}`"
            :aria-label="l(`${v.engine}, ${v.name.en}: play phrase ${i + 1}`, `${v.engine}, ${v.name.ru}: слушать фразу ${i + 1}`)" @click="play(v.id, p.id)">
            {{ playing === `${v.id}-${p.id}` ? '■' : '▶' }} {{ i + 1 }}
          </button>
        </div>
      </li>
    </ul>
  </div>
</template>
