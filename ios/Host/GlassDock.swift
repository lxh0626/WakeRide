import UIKit
import WebKit

extension WRLiveBridge {
    // Called synchronously by WKScriptMessageHandler on the main thread.
    @MainActor @objc(installDock:) static func installDock(_ web: WKWebView) {
        if #available(iOS 26.0, *), let sheet = web.superview {
            sheet.subviews.compactMap { $0 as? GlassDock }.forEach { $0.removeFromSuperview() }
            let dock = GlassDock(web: web)
            sheet.addSubview(dock)
            dock.translatesAutoresizingMaskIntoConstraints = false
            NSLayoutConstraint.activate([
                dock.centerXAnchor.constraint(equalTo: sheet.centerXAnchor),
                dock.bottomAnchor.constraint(equalTo: sheet.safeAreaLayoutGuide.bottomAnchor, constant: -6),
                dock.widthAnchor.constraint(equalTo: sheet.widthAnchor, constant: -32),
                dock.heightAnchor.constraint(equalToConstant: 64)
            ])
            web.evaluateJavaScript("window.enableGlassDock?.()") { _, error in
                if error != nil { dock.removeFromSuperview() }
            }
        }
    }

    @MainActor @objc(syncDock:state:) static func syncDock(_ web: WKWebView, state: NSDictionary) {
        if #available(iOS 26.0, *) {
            web.superview?.subviews.compactMap { $0 as? GlassDock }.first?.render(state)
        }
    }
}

@available(iOS 26.0, *)
@MainActor private final class GlassDock: UIView {
    private weak var web: WKWebView?
    private let bar = UIVisualEffectView(effect: UIGlassEffect(style: .regular))
    private let marker = UIView()
    private let actions = UIStackView()
    private var tabs: [UIButton] = []
    private let awake = UIButton(configuration: .prominentGlass())
    private let stop = UIButton(configuration: .glass())
    private var selected = -1
    private var revision = 0
    private let mint = UIColor { traits in
        traits.userInterfaceStyle == .dark
            ? UIColor(red: 0.34, green: 0.95, blue: 0.8, alpha: 1)
            : UIColor(red: 0.01, green: 0.41, blue: 0.36, alpha: 1)
    }

    init(web: WKWebView) {
        self.web = web
        super.init(frame: .zero)
        isHidden = true
        addSubview(bar)
        marker.backgroundColor = mint.withAlphaComponent(0.15)
        marker.layer.cornerCurve = .continuous
        marker.isUserInteractionEnabled = false
        bar.contentView.addSubview(marker)
        let items = [("守护", "shield"), ("我的路线", "point.topleft.down.to.point.bottomright.curvepath"), ("设置", "slider.horizontal.3")]
        for (index, item) in items.enumerated() {
            var config = UIButton.Configuration.plain()
            config.title = item.0
            config.image = UIImage(systemName: item.1) ?? UIImage(systemName: "map")
            config.preferredSymbolConfigurationForImage = UIImage.SymbolConfiguration(pointSize: 19, weight: .medium)
            config.imagePlacement = .top
            config.imagePadding = 3
            config.contentInsets = .zero
            config.titleTextAttributesTransformer = UIConfigurationTextAttributesTransformer { attributes in
                var result = attributes
                result.font = .systemFont(ofSize: 12, weight: .semibold)
                return result
            }
            let button = UIButton(configuration: config)
            button.tag = index
            button.accessibilityLabel = item.0
            button.addTarget(self, action: #selector(tapped(_:)), for: .touchUpInside)
            bar.contentView.addSubview(button)
            tabs.append(button)
        }
        actions.spacing = 10
        actions.isHidden = true
        addSubview(actions)
        awake.tintColor = UIColor(red: 0.02, green: 0.47, blue: 0.4, alpha: 1)
        stop.configuration?.title = "结束行程"
        stop.tintColor = .systemRed
        stop.setContentHuggingPriority(.required, for: .horizontal)
        stop.setContentCompressionResistancePriority(.required, for: .horizontal)
        for (index, button) in [awake, stop].enumerated() {
            button.tag = 3 + index
            button.titleLabel?.adjustsFontSizeToFitWidth = true
            button.titleLabel?.minimumScaleFactor = 0.75
            button.addTarget(self, action: #selector(tapped(_:)), for: .touchUpInside)
            actions.addArrangedSubview(button)
        }
    }

    required init?(coder: NSCoder) { return nil }

    override func layoutSubviews() {
        super.layoutSubviews()
        bar.frame = bounds
        actions.frame = bounds.insetBy(dx: 0, dy: 5)
        let width = (bounds.width - 12) / 3
        guard width > 0 else { return }
        for (i, button) in tabs.enumerated() {
            button.frame = CGRect(x: 6 + CGFloat(i) * width, y: 6, width: width, height: 52)
        }
        marker.layer.cornerRadius = 26
        if tabs.indices.contains(selected) { marker.frame = tabs[selected].frame }
    }

    func render(_ state: NSDictionary) {
        guard let mode = state["mode"] as? String, let seq = state["seq"] as? Int else { return }
        revision = seq
        let riding = mode == "ride"
        let animate = !isHidden && !UIAccessibility.isReduceMotionEnabled
        isHidden = !riding && mode != "nav"
        guard !isHidden else { return }
        let switching = bar.isHidden != riding
        bar.isHidden = riding
        actions.isHidden = !riding
        if riding {
            awake.configuration?.title = state["title"] as? String ?? "我醒了"
            awake.isEnabled = state["enabled"] as? Bool == true
        } else if let index = state["index"] as? Int, tabs.indices.contains(index) {
            layoutIfNeeded()
            selected = index
            for (i, button) in tabs.enumerated() {
                button.tintColor = i == index ? mint : .secondaryLabel
                button.accessibilityTraits = i == index ? [.button, .selected] : .button
            }
            let target = tabs[index].frame
            UIView.animate(withDuration: animate && !switching ? 0.34 : 0, delay: 0,
                           usingSpringWithDamping: 0.82, initialSpringVelocity: 0,
                           options: [.allowUserInteraction, .beginFromCurrentState]) {
                self.marker.frame = target
            }
        }
        if switching && animate {
            let view = riding ? actions as UIView : bar as UIView
            view.transform = CGAffineTransform(scaleX: 0.96, y: 0.94)
            UIView.animate(withDuration: 0.23) { view.transform = .identity }
        }
    }

    @objc private func tapped(_ sender: UIButton) {
        guard !isHidden, sender.isEnabled else { return }
        web?.evaluateJavaScript("window.glassTap?.(\(sender.tag),\(revision))", completionHandler: nil)
    }
}
