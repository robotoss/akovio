<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useData } from 'vitepress'
import { useLang } from './useLang'

const props = defineProps<{ code: string; title?: string }>()
const { isDark } = useData()
const { l } = useLang()

const svg = ref('')
const error = ref('')
const minWidth = ref('0')
const dialog = ref<HTMLDialogElement>()
const stage = ref<HTMLElement>()
const isOpen = ref(false)
const view = ref({ x: 0, y: 0, k: 1 })
const caption = computed(() => decodeURIComponent(props.title ?? ''))

const meaning = {
  native: ['Phone platform', 'Платформа телефона'], shared: ['Shared core', 'Общее ядро'], model: ['AI model', 'Модель ИИ'],
  guard: ['Check or decision', 'Проверка или решение'], stop: ['Refusal or error', 'Отказ или ошибка'],
} as const
const legend = computed(() => {
  const code = decodeURIComponent(props.code)
  return Object.entries(meaning).filter(([k]) => code.includes(`:::${k}`)).map(([k, [en, ru]]) => ({ k, en, ru }))
})

// Semantic node classes available in every flowchart: A[Text]:::shared
const palette = {
  dark: { native: ['#172c46', '#60a5fa'], shared: ['#14342f', '#2dd4bf'], model: ['#2f2350', '#a78bfa'], guard: ['#40300f', '#fbbf24'], stop: ['#451f26', '#fb7185'], text: '#e6e8ee', line: '#8b93a7', node: '#232630', group: '#1a1c23' },
  light: { native: ['#e3effd', '#2563eb'], shared: ['#dcf5ef', '#0f766e'], model: ['#ece7fd', '#6d28d9'], guard: ['#fdf0d0', '#b45309'], stop: ['#fde4e8', '#be123c'], text: '#1f2430', line: '#667085', node: '#f3f4f7', group: '#fafafc' },
}

let queue: Promise<unknown> = Promise.resolve()
let counter = 0

async function render() {
  const { default: mermaid } = await import('mermaid')
  const p = isDark.value ? palette.dark : palette.light
  mermaid.initialize({
    startOnLoad: false, securityLevel: 'strict', theme: 'base',
    fontFamily: 'Inter, ui-sans-serif, system-ui, sans-serif',
    flowchart: { curve: 'basis', padding: 14, nodeSpacing: 36, rankSpacing: 44, useMaxWidth: true },
    themeVariables: {
      darkMode: isDark.value, fontSize: '15px', background: 'transparent',
      primaryColor: p.node, primaryTextColor: p.text, primaryBorderColor: p.line,
      secondaryColor: p.shared[0], tertiaryColor: p.group,
      lineColor: p.line, textColor: p.text, mainBkg: p.node, nodeBorder: p.line,
      clusterBkg: p.group, clusterBorder: p.line, edgeLabelBackground: p.group,
      actorBkg: p.node, actorBorder: p.line, actorTextColor: p.text, signalColor: p.line, signalTextColor: p.text,
      noteBkgColor: p.guard[0], noteTextColor: p.text, noteBorderColor: p.guard[1],
      labelBoxBkgColor: p.node, labelTextColor: p.text, loopTextColor: p.text,
      transitionColor: p.line, stateLabelColor: p.text,
    },
  })
  let code = decodeURIComponent(props.code)
  if (/^\s*(flowchart|graph)\b/.test(code)) {
    for (const name of ['native', 'shared', 'model', 'guard', 'stop'] as const)
      code += `\nclassDef ${name} fill:${p[name][0]},stroke:${p[name][1]},color:${p.text}`
  }
  try {
    const id = `ak-${Math.random().toString(36).slice(2)}-${counter++}`
    const out = (await mermaid.render(id, code)).svg
    // Labels never shrink below about 11 px: a wide diagram scrolls instead.
    const width = Number(/viewBox="[-\d.]+ [-\d.]+ ([\d.]+)/.exec(out)?.[1] ?? 0)
    minWidth.value = `${Math.round(width * 0.73)}px`
    svg.value = out
    error.value = ''
  } catch (e) {
    error.value = String(e)
    console.error('[diagram]', e)
  }
}
// Mermaid keeps global state, so renders must not overlap.
const win = () => window as unknown as { __akQueue?: Promise<unknown> }
const schedule = () => { queue = (win().__akQueue ?? queue).then(render, render); win().__akQueue = queue }
onMounted(schedule)
watch([isDark, () => props.code], schedule)

const zoom = (f: number) => { view.value.k = Math.min(6, Math.max(0.3, view.value.k * f)) }
const reset = () => { view.value = { x: 0, y: 0, k: 1 } }
async function open() { isOpen.value = true; reset(); await nextTick(); dialog.value?.showModal() }

let from: { x: number; y: number } | null = null
const down = (e: PointerEvent) => {
  from = { x: e.clientX - view.value.x, y: e.clientY - view.value.y }
  stage.value?.setPointerCapture(e.pointerId)
}
const move = (e: PointerEvent) => { if (from) { view.value.x = e.clientX - from.x; view.value.y = e.clientY - from.y } }
const up = () => { from = null }
const key = (e: KeyboardEvent) => {
  if (e.key === '+' || e.key === '=') zoom(1.25)
  else if (e.key === '-') zoom(0.8)
  else if (e.key === '0') reset()
}
</script>

<template>
  <figure class="ak-diagram" :data-state="error ? 'error' : svg ? 'ready' : 'loading'">
    <pre v-if="error" class="ak-diagram-error">{{ error }}</pre>
    <div v-else class="ak-diagram-body" :style="{ '--min': minWidth }" v-html="svg" />
    <figcaption>
      <div>
        <strong>{{ caption }}</strong>
        <ul v-if="legend.length > 1" class="ak-legend">
          <li v-for="x in legend" :key="x.k" :data-k="x.k">{{ l(x.en, x.ru) }}</li>
        </ul>
      </div>
      <button v-if="svg" type="button" @click="open">{{ l('Enlarge', 'Увеличить') }}</button>
    </figcaption>
    <dialog v-if="isOpen" ref="dialog" class="ak-dialog" :aria-label="caption" @close="isOpen = false" @keydown="key">
      <header>
        <strong>{{ caption }}</strong>
        <button type="button" :aria-label="l('Zoom out', 'Уменьшить')" @click="zoom(0.8)">−</button>
        <button type="button" @click="reset">{{ Math.round(view.k * 100) }}%</button>
        <button type="button" :aria-label="l('Zoom in', 'Увеличить')" @click="zoom(1.25)">+</button>
        <button type="button" @click="dialog?.close()">{{ l('Close', 'Закрыть') }}</button>
      </header>
      <div ref="stage" class="ak-stage" @wheel.prevent="zoom($event.deltaY < 0 ? 1.1 : 0.9)" @pointerdown="down" @pointermove="move" @pointerup="up" @pointercancel="up">
        <div class="ak-canvas" :style="{ transform: `translate(${view.x}px, ${view.y}px) scale(${view.k})` }" v-html="svg" />
      </div>
    </dialog>
  </figure>
</template>
