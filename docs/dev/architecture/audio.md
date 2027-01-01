# Audio and background work

On each platform the audio layer has to handle routes, echo, background work and interruptions. The APIs below are candidates; nothing has been measured on devices.

## Real-time capture

The capture callback only moves samples into a bounded ring buffer.

::: danger Not allowed in the audio callback
Disk or network access, allocation of large objects, blocking calls and UI work.
:::

There is one input stream. Overflow raises an explicit signal. Use native DSP where needed, and 16 kHz mono only if a model requires it; keep timestamps through resampling. Raw frames do not cross the language bridge one by one.

## iOS

| Topic | Approach |
|---|---|
| Engine | `AVAudioEngine`, `AVAudioPlayerNode`, `AVAudioConverter`, `AVAudioUnitTimePitch` if needed |
| Session | `AVAudioSession` with `.playAndRecord` |
| Routes | System route picker, `availableInputs`, `preferredInput`; the OS decides the real route |
| Bluetooth | A2DP is output only; HFP is a two-way headset with other limits. For live translation set only the A2DP option: if a device supports both and both are allowed, iOS prefers HFP. We infer that the phone microphone stays the input; this has to be tested |
| Echo | Study voice processing and echo cancellation, and how `.voiceChat` or `.default` affects recognition, A2DP and HFP |
| Background | Only for an active session the user started |
| Events | Screen lock, calls and Siri, route change, media services reset, headphones removed. iOS 27 has [new interruption notifications](https://developer.apple.com/documentation/avfaudio/handling-audio-interruptions); iOS 17–26 need the old one |
| App life cycle | Scenes are required when building with the current SDK |

Check current SDKs and set the minimum OS version through availability checks, not arbitrarily. Live Activity, Control Center and App Intents come only after the main mode works, if useful and allowed.

## Android

| Topic | Approach |
|---|---|
| Engine | `AudioRecord` and `AudioTrack`, or Oboe/AAudio after a comparison |
| Routes | `AudioManager`, `AudioRouting`, a communication device when the profile needs it |
| Echo | Audio focus, noise suppression and echo cancellation where supported |
| Background | Foreground service of type microphone, plus mediaPlayback if needed, started while the app is visible. Without it, Android 17 [silently mutes](https://developer.android.com/about/versions/17/changes/bg-audio) background sound |
| Permission | `RECORD_AUDIO`, system notification with a Stop button. If notifications are denied, [it is hidden](https://developer.android.com/develop/ui/views/notifications/notification-permission), so Stop must also be easy to reach in the app; follow the rules of the current target SDK |
| Events | Vendor battery policy, Bluetooth, interruptions, route changes. During a call or when another app takes the microphone, we get [silence instead of an error](https://developer.android.com/media/platform/sharing-audio-input): detect it and show a gap |

Background restrictions are respected, never bypassed. All permissions are listed under [privacy](/dev/privacy/#permissions).

## Routes and echo

Input comes from the phone, a headset or an external microphone. The screen shows the route actually in use, not only the requested one. Microphone and playback work in parallel with headphones. With the speaker, the app needs echo cancellation with an echo reference and feedback tests; otherwise it falls back to half duplex and says so. The other person must not be muted uncontrollably while the translation plays.

```mermaid Choosing the duplex mode
flowchart TB
  Out{"Output route"}:::guard -->|headphones| Full["Capture and play in parallel"]:::native
  Out -->|speaker| Echo{"Echo cancellation passes tests?"}:::guard
  Echo -->|yes| Full
  Echo -->|no| Half["Half duplex, stated openly"]:::stop
```

## When headphones are disconnected

Private translation must not suddenly play from the speaker. The app pauses or asks for confirmation.

## What is not promised

We do not promise that the app works after a force quit or against OS restrictions, or that capture and output routes work before they are proven on physical hardware. A lost audio session is shown as a gap, see [Session and state](/dev/architecture/session-lifecycle).

## References

- [AVAudioSession A2DP option](https://developer.apple.com/documentation/avfaudio/avaudiosession/categoryoptions-swift.struct/allowbluetootha2dp)
- [Android AudioRecord](https://developer.android.com/reference/android/media/AudioRecord)
- [Android foreground service types](https://developer.android.com/develop/background-work/services/fgs/service-types)
