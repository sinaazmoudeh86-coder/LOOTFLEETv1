import UIKit
import Capacitor
import StoreKit

@UIApplicationMain
class AppDelegate: UIResponder, UIApplicationDelegate {

    var window: UIWindow?

    func application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        // Override point for customization after application launch.
        return true
    }

    func applicationWillResignActive(_ application: UIApplication) {
        // Sent when the application is about to move from active to inactive state. This can occur for certain types of temporary interruptions (such as an incoming phone call or SMS message) or when the user quits the application and it begins the transition to the background state.
        // Use this method to pause ongoing tasks, disable timers, and invalidate graphics rendering callbacks. Games should use this method to pause the game.
    }

    func applicationDidEnterBackground(_ application: UIApplication) {
        // Use this method to release shared resources, save user data, invalidate timers, and store enough application state information to restore your application to its current state in case it is terminated later.
        // If your application supports background execution, this method is called instead of applicationWillTerminate: when the user quits.
    }

    func applicationWillEnterForeground(_ application: UIApplication) {
        // Called as part of the transition from the background to the active state; here you can undo many of the changes made on entering the background.
    }

    func applicationDidBecomeActive(_ application: UIApplication) {
        // Restart any tasks that were paused (or not yet started) while the application was inactive. If the application was previously in the background, optionally refresh the user interface.
    }

    func applicationWillTerminate(_ application: UIApplication) {
        // Called when the application is about to terminate. Save data if appropriate. See also applicationDidEnterBackground:.
    }

    func application(_ app: UIApplication, open url: URL, options: [UIApplication.OpenURLOptionsKey: Any] = [:]) -> Bool {
        // Called when the app was launched with a url. Feel free to add additional processing here,
        // but if you want the App API to support tracking app url opens, make sure to keep this call
        return ApplicationDelegateProxy.shared.application(app, open: url, options: options)
    }

    // Push notifications: hand the APNs token to Capacitor's PushNotifications plugin
    func application(_ application: UIApplication, didRegisterForRemoteNotificationsWithDeviceToken deviceToken: Data) {
        NotificationCenter.default.post(name: .capacitorDidRegisterForRemoteNotifications, object: deviceToken)
    }

    func application(_ application: UIApplication, didFailToRegisterForRemoteNotificationsWithError error: Error) {
        NotificationCenter.default.post(name: .capacitorDidFailToRegisterForRemoteNotifications, object: error)
    }

    func application(_ application: UIApplication, continue userActivity: NSUserActivity, restorationHandler: @escaping ([UIUserActivityRestoring]?) -> Void) -> Bool {
        // Called when the app was launched with an activity, including Universal Links.
        // Feel free to add additional processing here, but if you want the App API to support
        // tracking app url opens, make sure to keep this call
        return ApplicationDelegateProxy.shared.application(application, continue: userActivity, restorationHandler: restorationHandler)
    }

}

// MARK: - Loot Fleet Pro: StoreKit 2 bridge (JS name "LFStore")

@objc(LFStorePlugin)
public class LFStorePlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "LFStorePlugin"
    public let jsName = "LFStore"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "product", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "purchase", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "entitlements", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "restore", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "manage", returnType: CAPPluginReturnPromise)
    ]
    private var updates: Task<Void, Never>?

    override public func load() {
        // renewals, Ask to Buy approvals and refunds that arrive while the app runs
        updates = Task.detached { [weak self] in
            for await result in Transaction.updates {
                if case .verified(let t) = result { await t.finish() }
                self?.notifyListeners("transaction", data: ["jws": result.jwsRepresentation])
            }
        }
    }

    @objc func product(_ call: CAPPluginCall) {
        let id = call.getString("id") ?? ""
        Task {
            do {
                guard let p = try await Product.products(for: [id]).first else { call.reject("not_found"); return }
                call.resolve(["id": p.id, "price": p.displayPrice, "title": p.displayName])
            } catch { call.reject(error.localizedDescription) }
        }
    }

    @objc func purchase(_ call: CAPPluginCall) {
        let id = call.getString("id") ?? ""
        let account = call.getString("account") ?? ""
        Task {
            do {
                guard let p = try await Product.products(for: [id]).first else { call.reject("not_found"); return }
                var opts: Set<Product.PurchaseOption> = []
                if let u = UUID(uuidString: account) { opts.insert(.appAccountToken(u)) }
                switch try await p.purchase(options: opts) {
                case .success(let result):
                    var expires: Double = 0
                    if case .verified(let t) = result { expires = (t.expirationDate?.timeIntervalSince1970 ?? 0) * 1000; await t.finish() }
                    call.resolve(["status": "success", "jws": result.jwsRepresentation, "expires": expires])
                case .userCancelled: call.resolve(["status": "cancelled"])
                case .pending: call.resolve(["status": "pending"])
                @unknown default: call.resolve(["status": "unknown"])
                }
            } catch { call.reject(error.localizedDescription) }
        }
    }

    // Every current entitlement as a signed JWS for the server, plus the ones StoreKit
    // verified on device (so a guest gets Pro right away, before any account exists).
    private func current() async -> [String: Any] {
        var jws: [String] = []
        var active: [[String: Any]] = []
        for await r in Transaction.currentEntitlements {
            jws.append(r.jwsRepresentation)
            if case .verified(let t) = r, t.revocationDate == nil {
                active.append(["id": t.productID, "expires": (t.expirationDate?.timeIntervalSince1970 ?? 0) * 1000])
            }
        }
        return ["jws": jws, "active": active]
    }

    @objc func entitlements(_ call: CAPPluginCall) {
        Task { call.resolve(await self.current()) }
    }

    @objc func restore(_ call: CAPPluginCall) {
        Task {
            do { try await AppStore.sync() } catch { call.reject(error.localizedDescription); return }
            call.resolve(await self.current())
        }
    }

    @objc func manage(_ call: CAPPluginCall) {
        Task { @MainActor in
            if let scene = UIApplication.shared.connectedScenes.first(where: { $0.activationState == .foregroundActive }) as? UIWindowScene
                ?? UIApplication.shared.connectedScenes.first as? UIWindowScene {
                try? await AppStore.showManageSubscriptions(in: scene)
            }
            call.resolve()
        }
    }
}

class LootFleetViewController: CAPBridgeViewController {
    override open func capacitorDidLoad() {
        bridge?.registerPluginInstance(LFStorePlugin())
    }
}
