import SwiftUI

/// About window with app info, version, and credits.
struct AboutView: View {
    private let appVersion = Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? "1.0"
    private let buildNumber = Bundle.main.infoDictionary?["CFBundleVersion"] as? String ?? "1"

    var body: some View {
        VStack(spacing: 16) {
            // App icon
            Image(nsImage: NSApp.applicationIconImage)
                .resizable()
                .frame(width: 96, height: 96)
                .shadow(color: .black.opacity(0.15), radius: 8, y: 4)

            // App name
            Text("AppCleaner")
                .font(.title)
                .fontWeight(.bold)

            // Version
            Text("Version \(appVersion) (\(buildNumber))")
                .font(.subheadline)
                .foregroundStyle(.secondary)

            Divider()
                .frame(width: 200)

            // Description
            Text("Find and remove leftover files\nwhen uninstalling macOS apps.")
                .font(.subheadline)
                .foregroundStyle(.secondary)
                .multilineTextAlignment(.center)

            Divider()
                .frame(width: 200)

            // Credits
            VStack(spacing: 4) {
                Text("Built with SwiftUI")
                    .font(.caption)
                    .foregroundStyle(.tertiary)
                Text("\u{00A9} 2026 OpenClaw")
                    .font(.caption)
                    .foregroundStyle(.tertiary)
            }
        }
        .padding(32)
        .frame(width: 320)
    }
}
