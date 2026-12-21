import Foundation
import WebKit

/// The origin must stay stable across app updates so the journal remains
/// available even when iOS installs the bundle at a different path.
final class BundledSite: NSObject, WKURLSchemeHandler {
    static let scheme = "sipacademy"
    static let startPage = URL(string: "\(scheme)://localhost/index.html?native=1")!

    private static let types = [
        "html": "text/html; charset=utf-8",
        "css": "text/css; charset=utf-8",
        "js": "text/javascript; charset=utf-8",
        "mjs": "text/javascript; charset=utf-8",
        "json": "application/json",
        "webmanifest": "application/manifest+json",
        "wasm": "application/wasm",
        "gbc": "application/octet-stream",
        "svg": "image/svg+xml",
        "png": "image/png",
        "webp": "image/webp",
        "woff2": "font/woff2",
        "wav": "audio/wav",
        "mp3": "audio/mpeg",
        "ogg": "audio/ogg"
    ]

    private let root = Bundle.main.url(forResource: "www", withExtension: nil)?.resolvingSymlinksInPath()

    private func resource(for url: URL) -> URL? {
        guard let root, url.scheme == Self.scheme, url.host == Self.startPage.host,
              url.port == nil, url.user == nil, url.password == nil,
              let path = URLComponents(url: url, resolvingAgainstBaseURL: false)?.path,
              path.hasPrefix("/"), !path.contains("\\"), !path.contains("\0") else { return nil }

        let segments = path.dropFirst().split(separator: "/", omittingEmptySubsequences: false)
        guard !segments.contains(where: { $0.isEmpty || $0 == "." || $0 == ".." }) else { return nil }
        let file = root.appendingPathComponent(String(path.dropFirst())).resolvingSymlinksInPath()
        return file.pathComponents.starts(with: root.pathComponents) ? file : nil
    }

    func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
        let request = task.request
        guard request.httpMethod == "GET" || request.httpMethod == "HEAD",
              let url = request.url, let file = resource(for: url),
              let type = Self.types[file.pathExtension.lowercased()] else {
            task.didFailWithError(URLError(.unsupportedURL))
            return
        }

        do {
            // Map local files and finish on the same callback. No pending work
            // can deliver data after WebKit cancels a task.
            let bytes = try Data(contentsOf: file, options: .mappedIfSafe)
            let headers = [
                "Content-Type": type, "Content-Length": String(bytes.count),
                "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"
            ]
            guard let response = HTTPURLResponse(url: url, statusCode: 200,
                                                 httpVersion: "HTTP/1.1", headerFields: headers) else {
                throw URLError(.badServerResponse)
            }
            task.didReceive(response)
            if request.httpMethod != "HEAD" { task.didReceive(bytes) }
            task.didFinish()
        } catch {
            task.didFailWithError(error)
        }
    }

    func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {}
}
