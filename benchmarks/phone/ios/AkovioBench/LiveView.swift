import AVFoundation
import Shared
import SwiftUI

@MainActor @Observable
final class LiveModel {
    private let live = Live(phone: ApplePhone(), sound: PhoneSound())
    private(set) var state: LiveState?
    private var refused: String?
    private var launched = false

    var recognizer = "tinyasr" {
        didSet { if !languages.contains(from) { from = languages.first ?? "" } }
    }
    var from = "el" {
        didSet { if !targets.contains(to) { to = targets.first ?? "" } }
    }
    var to = "ru" {
        didSet { if !voices.contains(voice) { voice = voices.first ?? "" } }
    }
    var voice = "ekaterina"
    var source = "mic"
    var minutes = 0

    var recognizers: [String] { LiveChoice.companion.recognizers }
    var languages: [String] { LiveChoice.companion.languages(recognizer: recognizer) }
    var targets: [String] { LiveChoice.companion.targets(from: from) }
    var voices: [String] { LiveChoice.companion.voices(to: to) }
    var running: Bool { state?.running ?? false }
    var status: String {
        if let refused { return refused }
        guard let s = state else { return "" }
        return s.seconds > 0 ? "\(s.status), \(s.seconds / 60):\(String(format: "%02d", s.seconds % 60))" : s.status
    }

    init() {
        _ = live.watch { [weak self] s in
            MainActor.assumeIsolated { self?.state = s }
        }
    }

    func start() { start(LiveChoice(recognizer: recognizer, from: from, to: to, source: source, minutes: Int32(minutes), voice: voice)) }

    /// Once: the view appears again on the way back from the live screen.
    func launch(_ text: String?) {
        if !launched, let text { start(text: text) }
        launched = true
    }

    private func start(text: String) {
        guard let c = LiveChoice.companion.parse(text: text) else { refused = "Cannot read \"\(text)\""; return }
        start(c)
    }

    private func start(_ choice: LiveChoice) {
        refused = nil
        guard choice.source == "mic" else { return live.start(choice: choice) }
        Task {
            _ = await AVAudioApplication.requestRecordPermission()  // without it, Live itself says so
            live.start(choice: choice)
        }
    }

    func stop() { live.stop() }
    func leave() { live.interrupt(reason: "Stopped: the app left the screen") }
}

struct LiveView: View {
    @Bindable var model: LiveModel

    var body: some View {
        List {
            Section {
                Text(model.status).font(.headline)
                if let s = model.state, s.lateMs >= 0 {
                    Text("Behind \(seconds(s.lateMs)) s, still to say \(seconds(s.waitingMs)) s").monospacedDigit()
                }
                Button(model.running ? "Stop" : "Start") { model.running ? model.stop() : model.start() }
            }
            if let s = model.state, !s.said.isEmpty || !s.heard.isEmpty {
                Section {
                    Text(s.said).font(.title.bold())
                    Text(s.heard).font(.title3)
                }
            }
            if !model.running {
                Section {
                    picker("Recognizer", $model.recognizer, model.recognizers)
                    picker("From", $model.from, model.languages)
                    picker("To", $model.to, model.targets)
                    picker("Voice", $model.voice, model.voices)
                    picker("Sound", $model.source, ["mic", "recordings"])
                    Picker("Stop after", selection: $model.minutes) {
                        Text("no limit").tag(0)
                        Text("10 min").tag(10)
                        Text("60 min").tag(60)
                    }
                }
            }
        }
        .navigationTitle("Live translation")
        .navigationBarTitleDisplayMode(.inline)
    }

    private func picker(_ title: String, _ value: Binding<String>, _ options: [String]) -> some View {
        Picker(title, selection: value) { ForEach(options, id: \.self) { Text($0).tag($0) } }
    }

    private func seconds(_ ms: Int32) -> String { String(format: "%.1f", Double(ms) / 1000) }
}
