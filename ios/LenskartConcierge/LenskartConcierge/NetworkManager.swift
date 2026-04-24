//
//  NetworkManager.swift
//  LenskartConcierge
//
//  Created by Athul sai on 24/04/26.
//

import Foundation
import SwiftUI
import Combine

struct ChatMessage: Identifiable {
    let id = UUID()
    let text: String
    let isUser: Bool
}

@MainActor
class NetworkManager: ObservableObject {
    @Published var messages: [ChatMessage] = []
    @Published var isTyping = false

    // The session ID keeps the Bedrock Agent memory alive
    private var sessionId: String? = nil

    // Lambda Function URL
    private let apiUrl = URL(string: "https://cyczornakjazv7abfa5cmk7jju0omuwh.lambda-url.ap-south-1.on.aws/")!

    func sendMessage(_ text: String, region: String = "UAE") async {
        let userMsg = ChatMessage(text: text, isUser: true)
        messages.append(userMsg)
        isTyping = true

        var request = URLRequest(url: apiUrl)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")

        var payload: [String: Any] = [
            "user_text": text,
            "store_region": region
        ]

        if let currentSession = sessionId {
            payload["session_id"] = currentSession
        }

        do {
            request.httpBody = try JSONSerialization.data(withJSONObject: payload)
            let (data, _) = try await URLSession.shared.data(for: request)

            if let json = try JSONSerialization.jsonObject(with: data) as? [String: Any] {
                // Save the session ID for the next message
                if let returnedSession = json["session_id"] as? String {
                    self.sessionId = returnedSession
                }

                if let reply = json["response"] as? String {
                    let agentMsg = ChatMessage(text: reply.trimmingCharacters(in: .whitespacesAndNewlines), isUser: false)
                    messages.append(agentMsg)
                }
            }
        } catch {
            messages.append(ChatMessage(text: "Connection error. Please try again.", isUser: false))
        }

        isTyping = false
    }
}
