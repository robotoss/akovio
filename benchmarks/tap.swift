// Plays the role of a microphone for live-speech tests: writes the sound of ONE app to standard output
// as 16 kHz mono float samples. Nothing is saved, other apps are not heard.
//   swiftc -O benchmarks/tap.swift -o benchmarks/.cache/tap/tap
//   tap list                 apps that have audio, with their process ids
//   tap PID[,PID...] SECONDS  the speakers stay silent while the tap runs
import AVFoundation
import CoreAudio

func fail(_ text: String) -> Never { FileHandle.standardError.write((text + "\n").data(using: .utf8)!); exit(1) }
func check(_ status: OSStatus, _ what: String) { if status != noErr { fail("\(what): error \(status)") } }
func address(_ s: AudioObjectPropertySelector) -> AudioObjectPropertyAddress {
    .init(mSelector: s, mScope: kAudioObjectPropertyScopeGlobal, mElement: kAudioObjectPropertyElementMain)
}
func read<T>(_ id: AudioObjectID, _ s: AudioObjectPropertySelector, _ value: T) -> T {
    var a = address(s), v = value, n = UInt32(MemoryLayout<T>.size)
    _ = withUnsafeMutablePointer(to: &v) { AudioObjectGetPropertyData(id, &a, 0, nil, &n, $0) }
    return v
}

let system = AudioObjectID(kAudioObjectSystemObject)
var listAddress = address(kAudioHardwarePropertyProcessObjectList), size: UInt32 = 0
check(AudioObjectGetPropertyDataSize(system, &listAddress, 0, nil, &size), "process list")
var objects = [AudioObjectID](repeating: 0, count: Int(size) / 4)
check(AudioObjectGetPropertyData(system, &listAddress, 0, nil, &size, &objects), "process list")
let processes = objects.map { ($0, read($0, kAudioProcessPropertyPID, pid_t(0)),
                               read($0, kAudioProcessPropertyBundleID, "" as CFString) as String,
                               read($0, kAudioProcessPropertyIsRunningOutput, UInt32(0))) }
let args = CommandLine.arguments
if args.count == 2, args[1] == "list" {
    for p in processes { print(p.1, p.2, p.3 == 1 ? "playing" : "silent") }
    exit(0)
}
guard args.count == 3, let seconds = Double(args[2]) else { fail("usage: tap list | tap PID[,PID] SECONDS") }
let wanted = Set(args[1].split(separator: ",").compactMap { pid_t($0) })
let chosen = processes.filter { wanted.contains($0.1) }.map { $0.0 }
if chosen.count != wanted.count { fail("no such audio process") }

let description = CATapDescription(monoMixdownOfProcesses: chosen)
description.isPrivate = true
description.muteBehavior = .mutedWhenTapped
var tap = AudioObjectID(0)
check(AudioHardwareCreateProcessTap(description, &tap), "create tap")
var format = read(tap, kAudioTapPropertyFormat, AudioStreamBasicDescription())
// The tap has no clock of its own, so the current output device drives it.
let speaker = read(system, kAudioHardwarePropertyDefaultSystemOutputDevice, AudioObjectID(0))
let speakerID = read(speaker, kAudioDevicePropertyDeviceUID, "" as CFString) as String
let aggregate: [String: Any] = [
    kAudioAggregateDeviceMainSubDeviceKey: speakerID, kAudioAggregateDeviceSubDeviceListKey: [[kAudioSubDeviceUIDKey: speakerID]],
    kAudioAggregateDeviceNameKey: "akovio-tap", kAudioAggregateDeviceUIDKey: UUID().uuidString,
    kAudioAggregateDeviceIsPrivateKey: true, kAudioAggregateDeviceTapAutoStartKey: true,
    kAudioAggregateDeviceTapListKey: [[kAudioSubTapUIDKey: description.uuid.uuidString]]]
var device = AudioObjectID(0)
check(AudioHardwareCreateAggregateDevice(aggregate as CFDictionary, &device), "create device")

let input = AVAudioFormat(streamDescription: &format)!
let output = AVAudioFormat(commonFormat: .pcmFormatFloat32, sampleRate: 16000, channels: 1, interleaved: false)!
let converter = AVAudioConverter(from: input, to: output)!
let queue = DispatchQueue(label: "tap")
var written = 0
var proc: AudioDeviceIOProcID?
check(AudioDeviceCreateIOProcIDWithBlock(&proc, device, queue) { _, data, _, _, _ in
    guard let buffer = AVAudioPCMBuffer(pcmFormat: input, bufferListNoCopy: data, deallocator: nil) else { return }
    let result = AVAudioPCMBuffer(pcmFormat: output, frameCapacity: AVAudioFrameCount(Double(buffer.frameLength) * 16000 / input.sampleRate) + 64)!
    var used = false
    converter.convert(to: result, error: nil) { _, status in
        status.pointee = used ? .noDataNow : .haveData
        used = true
        return buffer
    }
    let n = Int(result.frameLength)
    written += n
    FileHandle.standardOutput.write(Data(bytes: result.floatChannelData![0], count: n * 4))
}, "create reader")
check(AudioDeviceStart(device, proc), "start")
Thread.sleep(forTimeInterval: seconds)
AudioDeviceStop(device, proc)
queue.sync {}
AudioHardwareDestroyAggregateDevice(device)
AudioHardwareDestroyProcessTap(tap)
FileHandle.standardError.write("\(Double(written) / 16000) s\n".data(using: .utf8)!)
