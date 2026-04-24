//
//  ContentView.swift
//  LenskartConciergeAppClip
//
//  Created by Athul sai on 24/04/26.
//

import SwiftUI

struct ContentView: View {
    @StateObject private var networkManager = NetworkManager()
    @State private var inputText: String = ""

    // In a real App Clip, this comes from the QR Code payload.
    // For the demo, we hardcode it to UAE to show off the Arabic RTL feature.
    var currentRegion = "UAE"

    var body: some View {
        VStack {
            // Header
            HStack {
                Image(systemName: "eyeglasses")
                    .font(.title2)
                Text("Lenskart Concierge")
                    .font(.headline)
                Spacer()
                Text(currentRegion)
                    .font(.caption)
                    .padding(.horizontal, 8)
                    .padding(.vertical, 4)
                    .background(Color.gray.opacity(0.2))
                    .cornerRadius(8)
            }
            .padding()
            .background(Color(UIColor.systemBackground).shadow(radius: 1))

            // Chat History
            ScrollViewReader { proxy in
                ScrollView {
                    VStack(spacing: 12) {
                        ForEach(networkManager.messages) { message in
                            MessageBubble(message: message)
                                .id(message.id)
                        }
                        if networkManager.isTyping {
                            HStack {
                                Text("Agent is typing...")
                                    .font(.caption)
                                    .foregroundColor(.gray)
                                    .italic()
                                Spacer()
                            }
                            .padding(.horizontal)
                        }
                    }
                    .padding(.vertical)
                }
                .onChange(of: networkManager.messages.count) { _ in
                    if let lastId = networkManager.messages.last?.id {
                        withAnimation {
                            proxy.scrollTo(lastId, anchor: .bottom)
                        }
                    }
                }
            }

            // Input Area
            HStack {
                TextField("Ask anything...", text: $inputText)
                    .padding(12)
                    .background(Color(UIColor.secondarySystemBackground))
                    .cornerRadius(20)

                Button(action: {
                    let textToSend = inputText
                    inputText = ""
                    Task {
                        await networkManager.sendMessage(textToSend, region: currentRegion)
                    }
                }) {
                    Image(systemName: "arrow.up.circle.fill")
                        .font(.system(size: 32))
                        .foregroundColor(inputText.isEmpty ? .gray : .blue)
                }
                .disabled(inputText.isEmpty || networkManager.isTyping)
            }
            .padding()
        }
        // THE NATIVE FLEX: Dynamically flip layout for Arabic
        .environment(\.layoutDirection, ["UAE", "Saudi Arabia"].contains(currentRegion) ? .rightToLeft : .leftToRight)
    }
}

struct MessageBubble: View {
    let message: ChatMessage

    var body: some View {
        HStack {
            if message.isUser { Spacer() }

            Text(message.text)
                .padding(12)
                .background(message.isUser ? Color.blue : Color(UIColor.secondarySystemBackground))
                .foregroundColor(message.isUser ? .white : .primary)
                .cornerRadius(16)
                // Optional: ensure text itself aligns correctly
                .multilineTextAlignment(message.isUser ? .trailing : .leading)

            if !message.isUser { Spacer() }
        }
        .padding(.horizontal)
    }
}
