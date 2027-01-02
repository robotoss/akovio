import Shared
import SwiftUI

/// `devicectl device process launch … org.akovio.bench --run ID` starts a run at once.
@main
struct BenchApp: App {
    @State private var model = BenchModel()

    var body: some Scene {
        WindowGroup { BenchView(model: model) }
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
        let args = CommandLine.arguments
        let flag = args.firstIndex(of: "--run")
        start(flag.flatMap { args.indices.contains($0 + 1) ? args[$0 + 1] : nil })
    }

    func start(_ id: String?) { bench.start(id: id) }
}

struct BenchView: View {
    let model: BenchModel

    var body: some View {
        NavigationStack {
            List {
                if let s = model.state {
                    Section {
                        Text(s.status).font(.headline)
                        if !s.last.isEmpty { Text(s.last) }
                    }
                    if !s.busy {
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
        }
    }
}
