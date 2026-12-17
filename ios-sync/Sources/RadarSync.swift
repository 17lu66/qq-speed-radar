import SwiftUI
import UIKit
import ScreenCaptureKit
import CoreMedia
import Vision
import Combine

final class FrameReader: NSObject, SCStreamOutput {
    private var last = Date.distantPast
    private var previous: [String: Int] = [:]
    private let started = Date()
    var onValues: (([String: Int]) -> Void)?
    var onStop: (() -> Void)?
    func stream(_ stream: SCStream, didOutputSampleBuffer sampleBuffer: CMSampleBuffer, of type: SCStreamOutputType) {
        guard type == .screen else { return }
        let now = Date()
        if now.timeIntervalSince(started) >= 35 || ProcessInfo.processInfo.thermalState.rawValue >= ProcessInfo.ThermalState.serious.rawValue {
            onStop?(); return
        }
        guard now.timeIntervalSince(last) >= 3, let image = CMSampleBufferGetImageBuffer(sampleBuffer) else { return }
        last = now
        let req = VNRecognizeTextRequest()
        req.recognitionLevel = .fast
        req.recognitionLanguages = ["zh-Hans", "zh-Hant", "en-US"]
        req.usesLanguageCorrection = false
        // Limit recognition to the upper third of the landscape frame.
        req.regionOfInterest = CGRect(x: 0, y: 0.66, width: 1, height: 0.34)
        do { try VNImageRequestHandler(cvPixelBuffer: image, options: [:]).perform([req]) } catch { return }
        let lines = (req.results ?? []).compactMap { $0.topCandidates(1).first }.filter { $0.confidence >= 0.6 }.map(\.string)
        let current = AssetParser.parse(lines)
        let stable = current.filter { previous[$0.key] == $0.value }
        previous = current
        if !stable.isEmpty { onValues?(stable); if stable.count == AssetParser.aliases.count { onStop?() } }
    }
}

final class CaptureModel: NSObject, ObservableObject, SCContentSharingPickerObserver, SCStreamDelegate {
    @Published var status = "尚未開始"
    @Published var running = false
    @Published var pending: [String: Int] = [:]
    @Published var saved: [String: Int] = UserDefaults.standard.dictionary(forKey: "radar.balances")?.compactMapValues { $0 as? Int } ?? [:]
    @Published var savedAt = UserDefaults.standard.string(forKey: "radar.updated") ?? "尚未儲存"
    private var stream: SCStream?
    private var reader: FrameReader?
    private var timeout: Task<Void, Never>?
    private var requested = false
    private let queue = DispatchQueue(label: "radar.sync.ocr", qos: .utility)
    func choose() {
        guard !requested, !running else { return }
        guard ProcessInfo.processInfo.thermalState.rawValue < ProcessInfo.ThermalState.serious.rawValue else { status = "手機過熱，暫不開始"; return }
        pending = [:]; requested = true; status = "請在系統選擇器授權螢幕擷取"
        let picker = SCContentSharingPicker.shared
        picker.add(self); picker.isActive = true; picker.present()
    }
    func contentSharingPicker(_ picker: SCContentSharingPicker, didUpdateWith filter: SCContentFilter, for stream: SCStream?) {
        DispatchQueue.main.async { [weak self] in
            guard let self, self.requested, !self.running else { return }
            self.requested = false
            self.start(filter)
        }
    }
    func contentSharingPicker(_ picker: SCContentSharingPicker, didCancelFor stream: SCStream?) {
        DispatchQueue.main.async { [weak self] in self?.stop("已取消擷取") }
    }
    func contentSharingPickerStartDidFailWithError(_ error: Error) {
        DispatchQueue.main.async { [weak self] in self?.stop("授權失敗：\(error.localizedDescription)") }
    }
    func stream(_ stream: SCStream, didStopWithError error: Error) {
        DispatchQueue.main.async { [weak self] in self?.stop("擷取結束：\(error.localizedDescription)") }
    }
    private func start(_ filter: SCContentFilter) {
        let config = SCStreamConfiguration()
        config.width = 1600; config.height = 740
        config.minimumFrameInterval = CMTime(value: 1, timescale: 1)
        config.capturesAudio = false
        let output = FrameReader()
        output.onValues = { [weak self] values in DispatchQueue.main.async { guard let self, self.running else { return }; self.pending.merge(values) { _, new in new } } }
        output.onStop = { [weak self] in DispatchQueue.main.async { self?.stop("辨識完成、到時或過熱，已停止") } }
        let sc = SCStream(filter: filter, configuration: config, delegate: self)
        do { try sc.addStreamOutput(output, type: .screen, sampleHandlerQueue: queue) } catch { stop("初始化失敗：\(error.localizedDescription)"); return }
        stream = sc; reader = output; running = true; status = "切回飛車大廳，35 秒後自動停止"
        Task { @MainActor in
            do { try await sc.startCapture(); if !self.running { try? await sc.stopCapture() } }
            catch { self.stop("擷取失敗：\(error.localizedDescription)") }
        }
        timeout = Task { @MainActor [weak self] in
            try? await Task.sleep(nanoseconds: 35_000_000_000)
            guard !Task.isCancelled else { return }
            self?.stop("已停止，請確認辨識結果")
        }
    }
    func stop(_ message: String = "已停止，請確認辨識結果") {
        requested = false; running = false; status = message; timeout?.cancel(); timeout = nil
        let old = stream; stream = nil; reader = nil
        SCContentSharingPicker.shared.remove(self)
        SCContentSharingPicker.shared.isActive = false
        if let old { Task { try? await old.stopCapture() } }
    }
    func confirm() {
        guard !running, !pending.isEmpty else { return }
        saved.merge(pending) { _, new in new }; pending = [:]
        savedAt = ISO8601DateFormatter().string(from: Date())
        UserDefaults.standard.set(saved, forKey: "radar.balances")
        UserDefaults.standard.set(savedAt, forKey: "radar.updated")
    }
}

@main struct RadarSyncApp: App {
    @StateObject private var model = CaptureModel()
    @State private var agreed = false
    var body: some Scene {
        WindowGroup {
            NavigationStack {
                Form {
                    Section("短時同步 · 實機驗證版") {
                        Text("只在飛車大廳使用。系統將擷取螢幕，請勿切到其他私人 App。35 秒自動停止；不錄音、不存圖片、不傳網路。")
                        Toggle("我了解並同意本次螢幕擷取", isOn: $agreed).disabled(model.running)
                        Button("啟動系統擷取選擇器") { model.choose(); agreed = false }.disabled(!agreed || model.running)
                        Button("停止擷取", role: .destructive) { model.stop() }
                        Text(model.status).font(.footnote)
                    }
                    Section("待確認數字") {
                        if model.pending.isEmpty { Text("尚無可靠結果；圖示型餘額尚未校準。") }
                        ForEach(model.pending.keys.sorted(), id: \.self) { key in LabeledContent(key, value: String(model.pending[key] ?? 0)) }
                        Button("確認並儲存在本機") { model.confirm() }.disabled(model.running || model.pending.isEmpty)
                    }
                    Section("已確認資產") {
                        ForEach(AssetParser.aliases.map { $0.0 }, id: \.self) { key in LabeledContent(key, value: model.saved[key].map(String.init) ?? "未同步") }
                        Text(model.savedAt).font(.caption)
                    }
                    Section("飛車雷達") {
                        Button("複製已確認數字至飛車雷達") {
                            if let json = try? JSONSerialization.data(withJSONObject: model.saved),
                               let str = String(data: json, encoding: .utf8) {
                                UIPasteboard.general.setItems([["public.utf8-plain-text": str]], options: [.localOnly: true, .expirationDate: Date().addingTimeInterval(90)])
                                model.status = "已複製 90 秒。到網頁「我的」貼上並確認。"
                            }
                        }.disabled(model.saved.isEmpty)
                        Link("開啟既有網頁", destination: URL(string: "https://17lu66.github.io/qq-speed-radar/")!)
                        Text("本版尚未接通私人雲端資料庫；遊玩時數、圖示校準及比賽辨識尚未驗證。")
                    }
                }.navigationTitle("飛車雷達 Sync")
            }.preferredColorScheme(.dark)
        }
    }
}
