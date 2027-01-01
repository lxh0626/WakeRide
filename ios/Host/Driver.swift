import Foundation
import ActivityKit
import UserNotifications

@objc(WRLiveBridge) final class WRLiveBridge: NSObject {
    @objc(markTimeSensitive:) static func markTimeSensitive(_ content: UNMutableNotificationContent) {
        content.interruptionLevel = .timeSensitive
    }

    @objc(updateJSONString:) static func updateJSONString(_ text: NSString) {
        let json = text as String
        Task { @MainActor in
            if json == "{}" { RideDriver.shared.submit(nil); return }
            guard let state = try? JSONDecoder().decode(RideState.self, from: Data(json.utf8)) else { return }
            RideDriver.shared.submit(state)
        }
    }
}

@MainActor final class RideDriver {
    static let shared = RideDriver()
    private var tail: Task<Void, Never>?
    private var failedSession: String?
    private var started: String?
    private var lastSnapshot = Date.distantPast
    private var lastPhase = ""
    func submit(_ state: RideState?) {
        let prior = tail
        tail = Task { @MainActor in
            await prior?.value
            await apply(state)
        }
    }
    private func apply(_ state: RideState?) async {
        for item in Activity<RideAttributes>.activities where item.attributes.session != state?.session {
            await item.end(nil, dismissalPolicy: .immediate)
        }
        guard let s = state else {
            failedSession = nil
            started = nil
            lastPhase = ""
            lastSnapshot = .distantPast
            return
        }
        let expires = s.usesGPS && s.check > 0 ? Date(timeIntervalSince1970: s.check + 15) : nil
        let content = ActivityContent(state: s, staleDate: expires)
        if let current = Activity<RideAttributes>.activities.first(where: { $0.attributes.session == s.session }) {
            await current.update(content)
            return
        }
        if started == s.session { return }
        if failedSession == s.session || !ActivityAuthorizationInfo().areActivitiesEnabled {
            fallback(s)
            return
        }
        do {
            _ = try Activity<RideAttributes>.request(attributes: RideAttributes(session: s.session), content: content, pushType: nil)
            started = s.session
        } catch {
            failedSession = s.session
            fallback(s)
        }
    }
    private func fallback(_ s: RideState) {
        guard s.phase != lastPhase || Date().timeIntervalSince(lastSnapshot) >= 300 else { return }
        lastPhase = s.phase
        lastSnapshot = Date()
        let note = UNMutableNotificationContent()
        note.title = s.route + " · " + s.phase
        note.body = (s.old ? "等待定位" : s.distance) + " · " + Date().formatted(date: .omitted, time: .shortened) + " 更新 · 实时活动不可用"
        UNUserNotificationCenter.current().add(UNNotificationRequest(identifier: "wakeride.status", content: note, trigger: nil)) { _ in }
    }
}
