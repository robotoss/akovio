# Flows and states

The interface must be able to show every state listed here. For each one, the tables say what the person sees and what they can do. The shared UI state model will be designed from them.

## Main flow

```mermaid From first launch to a finished session
flowchart TB
  subgraph prepare["Prepare once"]
    direction LR
    Lang["Choose languages"]:::native --> Pack["Pack installed?"]:::guard
    Pack -->|no| Load["Show size, download"]:::native --> Ready["Ready to work offline"]:::shared
    Pack -->|yes| Ready
  end
  subgraph run["Every session"]
    direction LR
    Start["Press Start"]:::native --> Mic["Microphone allowed?"]:::guard
    Mic -->|no| Denied["Explain, link to settings"]:::stop
    Mic -->|yes| Run["Listen, translate, speak"]:::shared <--> Pause["Pause"]:::native
    Run --> End["Stop"]:::native
  end
  prepare --> run
```

Targets proposed for usability checks once models are ready: Start and Stop take one action, changing direction takes one clear action, and there are no extra mandatory screens. Check them with real tasks, not with “looks nice”.

## State catalog

Every error is localized and offers a clear action. The actions below are a design proposal.

### Setup and models

| State | The person sees | The person can |
|---|---|---|
| First run | Language choice | Pick languages; no account asked |
| No model | Missing pack and its size | Download or import |
| Downloading | Progress and size | Pause or cancel |
| Paused | Where the download stopped | Resume or cancel |
| No network | Download cannot continue | Retry later or import a file |
| Low storage | Space needed and available | Free space, remove packs |
| Corrupt pack | Pack failed its check | Delete and download again |
| Incompatible pack | Pack does not suit this phone or app version | Get a suitable version or delete |
| Ready to work offline | Start is available | Start |

A pack card shows languages, version, size, dependencies and license.

### Session

| State | The person sees | The person can |
|---|---|---|
| Microphone denied | Why it is needed | Open system settings; history and settings still work |
| Listening | Active microphone indicator | Pause, Stop |
| Translating | Progress of the current phrase | Pause, Stop |
| Speaking | Route and playback | Pause, Stop |
| Paused | Clear “paused” mark | Resume, Stop |
| Stopping | Session is closing | Wait; a second Stop does nothing |
| History disabled | Nothing is being saved | Enable history explicitly |

### Doubt and audio trouble

| State | The person sees | The person can |
|---|---|---|
| Uncertain language | Suggested language | Confirm or correct |
| Mixed language | Fragment in another language | Check the original |
| Overlap or echo | Speech overlapped or was heard twice | Ask to repeat, switch to headphones |
| Late translation | Translation lags behind | Keep reading, Pause |
| Headset disconnected | Route changed | Reconnect or confirm another output |
| Interrupted by a call | Session interrupted, gap noted | Resume when the OS allows |
| Background or lock | Session status, no text on the lock screen by default | Stop |
| Thermal or low memory | Device is hot or short of memory | Pause, reduce load |
| Error | What failed | Retry |

Uncertain speech is voiced with a hedge and marked on screen, see [ADR 0002](/dev/adr/0002-hedged-output). How sessions move between states is described in [Session and state](/dev/architecture/session-lifecycle).
