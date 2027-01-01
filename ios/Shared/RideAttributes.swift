import Foundation
import ActivityKit

struct RideAttributes: ActivityAttributes {
    let session: String
    struct ContentState: Codable, Hashable {
        let session, route, phase, distance: String
        let updated, check, eta, due: Double
        let old, usesGPS, danger: Bool
        let speed, done, total: Int
    }
}
typealias RideState = RideAttributes.ContentState
