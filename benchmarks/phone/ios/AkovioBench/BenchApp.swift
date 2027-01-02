import Shared
import SwiftUI

/// `devicectl device process launch … org.akovio.bench --run ID` starts a run at once,
/// `--live "tinyasr el ru mic 0"` the live translation, see LiveChoice.
@main
struct BenchApp: App {
    @State private var model = BenchModel()
    @State private var live = LiveModel()
    @Environment(\.scenePhase) private var phase

    var body: some Scene {
        WindowGroup {
            BenchView(model: model, live: live)
                .onChange(of: phase) { if phase == .background { live.leave() } }
        }
    }
}

@MainActor @Observable
final class BenchModel {
    private let bench = Bench(phone: ApplePhone())
    private(set) var state: Shared.State?

    init() {
        UIApplication.shared.isIdleTimerDisabled = true
        _ = bench.watch { [weak self] s in
            MainActor.assumeIsolated { self?.state = s }
        }
        start(Self.argument("--run"))
    }

    static func argument(_ name: String) -> String? {
        let args = CommandLine.arguments
        return args.firstIndex(of: name).flatMap { args.indices.contains($0 + 1) ? args[$0 + 1] : nil }
    }

    func start(_ id: String?) { bench.start(id: id) }
}

struct BenchView: View {
    let model: BenchModel
    let live: LiveModel
    @State private var showsLive = BenchModel.argument("--live") != nil

    var body: some View {
        NavigationStack {
            List {
                if let s = model.state {
                    Section {
                        Text(s.status).font(.headline)
                        if !s.last.isEmpty { Text(s.last) }
                    }
                    if !s.busy {
                        Section { Button("Live translation") { showsLive = true } }
                        Section {
                            ForEach(s.runs, id: \.self) { id in
                                Button(id) { model.start(id) }
                            }
                        }
                    }
                }
            }
            .navigationTitle(model.state?.run ?? "Akovio Bench")
            .navigationBarTitleDisplayMode(.inline)
            .navigationDestination(isPresented: $showsLive) { LiveView(model: live) }
            .task { live.launch(BenchModel.argument("--live")) }
        }
    }
}
