# Akovio for developers

Akovio listens through the phone's microphone, translates with models running on the device and, a couple of seconds later, speaks the translation into headphones. There is no server. This page shows what the system consists of, what happens inside and where to start.

<SystemMap />

Research and the system design are ready; **there is no app code yet**. This site is the only thing you can run.

## The path of one phrase

```mermaid From the microphone to the headphones
flowchart TB
  subgraph hear["Hear and understand"]
    direction LR
    Mic["Microphone"]:::native --> Asr["Recognition"]:::model --> Ok{"Is the text stable?"}:::guard
  end
  subgraph say["Translate and speak"]
    direction LR
    Mt["Translate one clause"]:::model --> Safe{"Numbers and “not” intact?"}:::guard --> Tts["Voice"]:::model --> Out["Headphones"]:::native
  end
  hear --> say
```

Draft text on the screen may change, but spoken words can't be taken back. That is why there is a check before the voice. We aim for a lag of 2–3 seconds; this is a goal and has not been measured. [From speech to translation](/dev/architecture/data-flow) has the details.

## Where to go next

| You want to | Go to |
|---|---|
| See which technologies and models we chose and why | [What we use and why](/dev/stack) |
| Learn where each piece of code will live | [Parts of the system](/dev/architecture/) |
| Do something useful today | [How to join in](/dev/workflow/) |
| Compare models | [Step 1: experiments](/dev/research/experiments), then [research](/dev/research/) |
| Work on a screen | [Screens](/dev/design/) |
| Look up an abbreviation or a number such as S1, R08 or Q-05 | [Terms and numbers](/dev/glossary) |

## What you can't change

::: danger Breaking one of these needs the owner's decision
- Recognition, translation and voice run on the phone. The app never turns to the cloud, even after an error.
- No server, accounts, analytics, ads, crash SDK or paid features.
- The interface is native: SwiftUI and UIKit on iOS, Views and XML on Android. No Compose, Flutter, React Native or WebView. The owner will look at Android once more in step 2 (Q-27).
- Nothing is invented: unclear speech is voiced with a hedge, and anything not measured is called a target.
:::

The full list with explanations is in [Parts of the system](/dev/architecture/).
