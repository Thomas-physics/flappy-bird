import SwiftUI
import WebKit

@main
struct FlappyBirdApp: App {
    var body: some Scene {
        WindowGroup {
            OfflineGame()
                .background(Color(red: 0.063, green: 0.055, blue: 0.133))
                .preferredColorScheme(.dark)
        }
    }
}

struct OfflineGame: UIViewRepresentable {
    func makeUIView(context: Context) -> WKWebView {
        let view = WKWebView()
        view.isOpaque = false
        view.scrollView.bounces = false
        if let page = Bundle.main.url(forResource: "index", withExtension: "html",
                                      subdirectory: "Game") {
            view.loadFileURL(page, allowingReadAccessTo: page.deletingLastPathComponent())
        }
        return view
    }

    func updateUIView(_ uiView: WKWebView, context: Context) {}
}
