import AVFoundation
import Shared

/// The iPhone's own microphone and whatever headphones are connected.
final class PhoneSound: LiveSound, @unchecked Sendable {
    private let session = AVAudioSession.sharedInstance()
    private var engine: AVAudioEngine?
    private var input: Microphone?
    private var watchers: [NSObjectProtocol] = []

    private static let headphones: Set<AVAudioSession.Port> = [.headphones, .bluetoothA2DP, .bluetoothLE, .usbAudio]
    private var connected: Bool { session.currentRoute.outputs.contains { Self.headphones.contains($0.portType) } }

    private struct Problem: Error { let text: String }
    private static let noHeadphones = "Connect headphones first: without them the phone would hear its own voice"

    private func prepare(_ microphone: Bool) throws {
        if microphone {
            // A2DP only: with the hands-free profile the headset would bring its own microphone and the sound of a call
            try session.setCategory(.playAndRecord, mode: .default, options: [.allowBluetoothA2DP])
        } else {
            try session.setCategory(.playback, mode: .default)
        }
    }

    func problem(microphone: Bool) -> String? {
        guard microphone else { return nil }
        guard AVAudioApplication.shared.recordPermission == .granted else { return "No permission for the microphone" }
        do { try prepare(true) } catch { return error.localizedDescription }
        return connected ? nil : Self.noHeadphones
    }

    func start(handle: Int64, microphone: Bool, stopped: @escaping (String) -> Void) -> SoundStart {
        do {
            return SoundStart(info: try open(Int(handle), microphone, Callback(stopped)), error: nil)
        } catch let p as Problem {
            return SoundStart(info: "", error: p.text)
        } catch {
            return SoundStart(info: "", error: error.localizedDescription)
        }
    }

    private final class Callback: @unchecked Sendable {
        let call: (String) -> Void
        init(_ call: @escaping (String) -> Void) { self.call = call }
    }

    private func open(_ handle: Int, _ microphone: Bool, _ stopped: Callback) throws -> String {
        try prepare(microphone)
        try session.setPreferredSampleRate(48000)
        try session.setPreferredIOBufferDuration(0.01)
        try session.setActive(true)
        if microphone {
            guard let own = session.availableInputs?.first(where: { $0.portType == .builtInMic }) else { throw Problem(text: "No built-in microphone") }
            try session.setPreferredInput(own)
            guard connected else { throw Problem(text: Self.noHeadphones) }
        }

        let engine = AVAudioEngine()
        self.engine = engine
        guard let spoken = AVAudioFormat(commonFormat: .pcmFormatInt16, sampleRate: 48000, channels: 1, interleaved: true),
              let mixed = AVAudioFormat(standardFormatWithSampleRate: 48000, channels: 1) else { throw Problem(text: "No sound format") }
        let source = AVAudioSourceNode(format: spoken) { _, _, frames, list in
            if let out = list.pointee.mBuffers.mData { _ = ab_live_pull(OpaquePointer(bitPattern: handle), out.assumingMemoryBound(to: Int16.self), Int32(frames)) }
            return noErr
        }
        engine.attach(source)
        engine.connect(source, to: engine.mainMixerNode, format: mixed)
        if microphone {
            let format = engine.inputNode.outputFormat(forBus: 0)
            guard format.sampleRate > 0, format.channelCount > 0, let microphone = Microphone(handle, format) else { throw Problem(text: "The microphone does not open") }
            input = microphone
            engine.inputNode.installTap(onBus: 0, bufferSize: 1024, format: format) { buffer, _ in microphone.push(buffer) }
        }
        engine.prepare()
        try engine.start()
        watch(engine, microphone, stopped)

        let route = session.currentRoute
        return "out \(route.outputs.map { "\($0.portName) (\($0.portType.rawValue))" }.joined(separator: ", ")), latency \(Int(session.outputLatency * 1000)) ms, buffer \(Int(session.ioBufferDuration * 1000)) ms"
            + (microphone ? ", mic \(route.inputs.map { "\($0.portName) (\($0.portType.rawValue))" }.joined(separator: ", ")), latency \(Int(session.inputLatency * 1000)) ms" : "")
    }

    private func watch(_ engine: AVAudioEngine, _ microphone: Bool, _ stopped: Callback) {
        let center = NotificationCenter.default
        watchers = [
            center.addObserver(forName: AVAudioSession.interruptionNotification, object: session, queue: nil) { n in
                if n.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt == AVAudioSession.InterruptionType.began.rawValue { stopped.call("Another app or a call took the sound") }
            },
            center.addObserver(forName: AVAudioSession.routeChangeNotification, object: session, queue: nil) { [weak self] _ in
                if microphone, let self, !self.connected { stopped.call("The headphones are disconnected") }
            },
            // The engine stops by itself when the sound hardware changes
            center.addObserver(forName: .AVAudioEngineConfigurationChange, object: engine, queue: nil) { [weak engine] _ in
                if engine?.isRunning != true { stopped.call("The sound switched to another device") }
            },
            center.addObserver(forName: AVAudioSession.mediaServicesWereResetNotification, object: session, queue: nil) { _ in stopped.call("The system restarted its sound") },
        ]
    }

    func stop() {
        watchers.forEach(NotificationCenter.default.removeObserver)
        watchers = []
        if input != nil { engine?.inputNode.removeTap(onBus: 0) }
        engine?.stop()
        input?.close()  // a last piece may still be on its way
        input = nil
        engine = nil
        try? session.setActive(false, options: .notifyOthersOnDeactivation)
    }
}

/// Brings the microphone to 16 kHz and hands it over. Runs on the tap's queue, not in the render block.
private final class Microphone: @unchecked Sendable {
    private let lock = NSLock()
    private var handle: Int?
    private let converter: AVAudioConverter
    private let out: AVAudioPCMBuffer
    private let ratio: Double

    init?(_ handle: Int, _ from: AVAudioFormat) {
        guard let to = AVAudioFormat(commonFormat: .pcmFormatInt16, sampleRate: 16000, channels: 1, interleaved: true),
              let converter = AVAudioConverter(from: from, to: to), let out = AVAudioPCMBuffer(pcmFormat: to, frameCapacity: 16000) else { return nil }
        (self.handle, self.converter, self.out, ratio) = (handle, converter, out, 16000 / from.sampleRate)
    }

    func push(_ buffer: AVAudioPCMBuffer) {
        lock.lock()
        defer { lock.unlock() }
        guard let handle, Double(buffer.frameLength) * ratio < Double(out.frameCapacity) else { return }
        nonisolated(unsafe) var next: AVAudioPCMBuffer? = buffer
        var error: NSError?
        converter.convert(to: out, error: &error) { _, status in
            defer { next = nil }
            status.pointee = next == nil ? .noDataNow : .haveData
            return next
        }
        if error == nil, out.frameLength > 0, let pcm = out.int16ChannelData { ab_live_push(OpaquePointer(bitPattern: handle), pcm[0], Int32(out.frameLength)) }
    }

    func close() {
        lock.lock()
        handle = nil
        lock.unlock()
    }
}
