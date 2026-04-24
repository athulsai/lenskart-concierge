//
//  LenskartConciergeAppClipApp.swift
//  LenskartConciergeAppClip
//
//  Created by Athul sai on 24/04/26.
//

import SwiftUI

@main
struct LenskartConciergeAppClipApp: App {
    // Default to UAE for the simulator demo
    @State private var storeRegion: String = "UAE"

    var body: some Scene {
        WindowGroup {
            ContentView(currentRegion: storeRegion)
                .onContinueUserActivity(NSUserActivityTypeBrowsingWeb) { userActivity in
                    // This runs when a user scans the QR code on the wall
                    guard let incomingURL = userActivity.webpageURL,
                          let components = URLComponents(url: incomingURL, resolvingAgainstBaseURL: true),
                          let queryItems = components.queryItems else {
                        return
                    }

                    // If the QR code URL is: https://app.lenskart.com/clip?region=Singapore
                    if let regionValue = queryItems.first(where: { $0.name == "region" })?.value {
                        self.storeRegion = regionValue
                    }
                }
        }
    }
}
