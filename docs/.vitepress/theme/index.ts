import { h } from 'vue'
import DefaultTheme from 'vitepress/theme'
import type { Theme } from 'vitepress'
import ProjectTable from './components/ProjectTable.vue'
import StatusSummary from './components/StatusSummary.vue'
import Planned from './components/Planned.vue'
import Diagram from './components/Diagram.vue'
import PhraseJourney from './components/PhraseJourney.vue'
import LagStrip from './components/LagStrip.vue'
import SystemMap from './components/SystemMap.vue'
import StepsLine from './components/StepsLine.vue'
import VoiceSamples from './components/VoiceSamples.vue'
import PageKind from './components/PageKind.vue'
import './style.css'

export default {
  extends: DefaultTheme,
  Layout: () => h(DefaultTheme.Layout, null, { 'doc-before': () => h(PageKind) }),
  enhanceApp({ app }) {
    for (const [name, c] of Object.entries({ ProjectTable, StatusSummary, Planned, Diagram, PhraseJourney, LagStrip, SystemMap, StepsLine, VoiceSamples }))
      app.component(name, c)
  },
} satisfies Theme
