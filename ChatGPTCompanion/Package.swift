// swift-tools-version:5.9
import PackageDescription

let package = Package(
    name: "Companion",
    platforms: [.macOS(.v13)],
    targets: [
        .executableTarget(
            name: "Companion",
            path: "Sources/Companion",
            linkerSettings: [
                .linkedFramework("AppKit"),
                .linkedFramework("WebKit"),
                .linkedFramework("Carbon"),
                .linkedFramework("ServiceManagement"),
            ]
        )
    ],
    swiftLanguageVersions: [.v5]
)
