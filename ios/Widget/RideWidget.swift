import ActivityKit
import WidgetKit
import SwiftUI
import Foundation

private let mint = Color(red: 0.38, green: 0.94, blue: 0.79)

private struct RidePanel: View {
    let s: RideState
    let stale: Bool
    private func time(_ seconds: Double) -> String {
        seconds > 0 ? Date(timeIntervalSince1970: seconds).formatted(date: .omitted, time: .shortened) : "—"
    }
    var body: some View {
        VStack(alignment: .leading, spacing: 7) {
            HStack {
                Label(s.route, systemImage: "bus.fill").lineLimit(1).privacySensitive()
                Spacer()
                Text(s.phase).foregroundStyle(s.danger ? Color.orange : mint)
            }.font(.subheadline.bold())
            HStack {
                if s.usesGPS {
                    Text(stale ? "等待定位" : s.distance).font(.title2.bold()).monospacedDigit()
                    Spacer()
                    Text(stale || s.eta <= 0 ? "预计到站 —" : "预计到站 " + time(s.eta))
                } else {
                    Text("定时叫醒").bold()
                }
                Spacer()
                Text("确认 \(s.done)/\(s.total)").foregroundStyle(mint)
            }.font(.subheadline).lineLimit(1).minimumScaleFactor(0.72)
            if s.usesGPS {
                HStack {
                    Text("定位 " + time(s.updated))
                    Spacer()
                    Text(stale ? "位置待更新" : "预计复查 " + time(s.check))
                    Spacer()
                    Text(stale || s.speed < 0 ? "— km/h" : "\(s.speed) km/h")
                }.font(.caption).foregroundStyle(.white.opacity(0.8)).monospacedDigit()
            }
            if s.due > 0 && !s.danger {
                Text((s.done > 0 ? "再次确认 " : "备用提醒 ") + time(s.due)).font(.caption).foregroundStyle(mint)
            }
        }.foregroundStyle(.white)
    }
}

@main struct WakeRideWidget: Widget {
    var body: some WidgetConfiguration {
        ActivityConfiguration(for: RideAttributes.self) { context in
            RidePanel(s: context.state, stale: context.isStale || context.state.old)
                .padding(.horizontal, 16).padding(.vertical, 12)
                .activityBackgroundTint(Color(red: 0.05, green: 0.16, blue: 0.18))
                .activitySystemActionForegroundColor(.white)
        } dynamicIsland: { context in
            let s = context.state
            let stale = context.isStale || s.old
            return DynamicIsland {
                DynamicIslandExpandedRegion(.bottom) {
                    RidePanel(s: s, stale: stale).padding(.horizontal, 5)
                }
            } compactLeading: {
                Image(systemName: s.danger ? "exclamationmark.triangle.fill" : "bus.fill")
                    .foregroundStyle(s.danger ? Color.orange : mint)
            } compactTrailing: {
                Text(s.danger ? "过站" : stale ? "待更新" : s.usesGPS ? s.distance : "定时")
                    .font(.caption.bold()).monospacedDigit().lineLimit(1).minimumScaleFactor(0.65)
            } minimal: {
                Image(systemName: s.danger ? "exclamationmark.triangle.fill" : "bus.fill")
                    .foregroundStyle(s.danger ? Color.orange : mint)
            }.keylineTint(s.danger ? Color.orange : mint)
        }
    }
}
