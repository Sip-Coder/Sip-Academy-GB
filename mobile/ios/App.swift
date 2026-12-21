import UIKit
import WebKit

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {}

final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession,
               options connectionOptions: UIScene.ConnectionOptions) {
        guard let scene = scene as? UIWindowScene else { return }
        let window = UIWindow(windowScene: scene)
        window.rootViewController = PlayerViewController()
        self.window = window
        window.makeKeyAndVisible()
    }

    // Also cover transient interruptions like the notification shade, when
    // WebKit may still consider the page visible.
    func sceneWillResignActive(_ scene: UIScene) {
        (window?.rootViewController as? PlayerViewController)?.setActive(false)
    }

    func sceneDidBecomeActive(_ scene: UIScene) {
        (window?.rootViewController as? PlayerViewController)?.setActive(true)
    }
}

final class PlayerViewController: UIViewController, WKNavigationDelegate {
    override var prefersStatusBarHidden: Bool { true }
    override var prefersHomeIndicatorAutoHidden: Bool { true }

    private weak var player: WKWebView?

    override func loadView() {
        let config = WKWebViewConfiguration()
        config.websiteDataStore = .default()
        config.allowsInlineMediaPlayback = true
        config.mediaTypesRequiringUserActionForPlayback = []
        config.allowsAirPlayForMediaPlayback = false
        config.setURLSchemeHandler(BundledSite(), forURLScheme: BundledSite.scheme)

        let game = WKWebView(frame: .zero, configuration: config)
        game.navigationDelegate = self
        game.underPageBackgroundColor = UIColor(named: "Surface") ?? .black
        // The player uses viewport-fit=cover and handles the notch, rounded
        // corners and home indicator with CSS safe-area-inset-* values.
        game.scrollView.contentInsetAdjustmentBehavior = .never
        game.scrollView.bounces = false
        game.scrollView.isScrollEnabled = false
        game.scrollView.pinchGestureRecognizer?.isEnabled = false
        game.isMultipleTouchEnabled = true
        game.allowsLinkPreview = false
        view = game
        player = game
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        player?.load(URLRequest(url: BundledSite.startPage))
    }

    func setActive(_ active: Bool) {
        let event = active ? "sip-resume" : "sip-suspend"
        player?.evaluateJavaScript("window.dispatchEvent(new Event('\(event)'))", completionHandler: nil)
    }

    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction) async -> WKNavigationActionPolicy {
        guard action.targetFrame?.isMainFrame == true, action.request.url == BundledSite.startPage else {
            return .cancel
        }
        return .allow
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        webView.load(URLRequest(url: BundledSite.startPage))
    }
}
