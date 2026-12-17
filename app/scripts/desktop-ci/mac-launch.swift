// Test helper only. Capture the installed app and an actual blank WKWebView
// with the same title, size and standard window controls.
import Cocoa
import Vision
import WebKit

let args = CommandLine.arguments
let bundle = URL(fileURLWithPath: args[1]).resolvingSymlinksInPath()
let prefix = args[2]
let required = Array(args.dropFirst(3))
let title = "Practice Exam"
let identifier = "dev.apcyprep.practice"
let data = NSHomeDirectory() + "/Library/WebKit/" + identifier + "/WebsiteData"

struct Failure: Error {
    let reason: String
    init(_ reason: String) { self.reason = reason }
}

func wait(_ seconds: Double, until done: () -> Bool) throws {
    let deadline = Date().addingTimeInterval(seconds)
    while !done() {
        if Date() >= deadline { throw Failure("timeout waiting for app or window") }
        RunLoop.current.run(until: Date().addingTimeInterval(0.1))
    }
}

@discardableResult
func command(_ path: String, _ arguments: [String]) throws -> String {
    let process = Process()
    process.executableURL = URL(fileURLWithPath: path)
    process.arguments = arguments
    let pipe = Pipe()
    process.standardOutput = pipe
    try process.run()
    let output = pipe.fileHandleForReading.readDataToEndOfFile()
    process.waitUntilExit()
    guard process.terminationStatus == 0 else { throw Failure(path + " failed") }
    return String(decoding: output, as: UTF8.self).trimmingCharacters(in: .whitespacesAndNewlines)
}

func normalized(_ text: String) -> String {
    text.lowercased().filter { $0.isLetter || $0.isNumber }
}

func matches(_ text: String) -> Bool {
    // Vision may read a right-aligned Choose before or after the count.
    // Consume one card at a time so a repeated count or action cannot
    // compensate for a missing one elsewhere, even across line wraps.
    var remaining = normalized(text)
    var index = 0
    while index < required.count {
        var next = normalized(required[index])
        index += 1
        if index < required.count && required[index] == "Choose" {
            let action = normalized(required[index])
            next = remaining.hasPrefix(action) ? action + next : next + action
            index += 1
        }
        guard !next.isEmpty, remaining.hasPrefix(next) else { return false }
        remaining.removeFirst(next.count)
    }
    return !required.isEmpty && remaining.isEmpty
}

func capture(_ id: Int, _ size: CGSize, _ name: String) throws -> String {
    let file = prefix + "-" + name
    try command("/usr/sbin/screencapture", ["-x", "-o", "-l\(id)", file + ".png"])
    let bytes = try Data(contentsOf: URL(fileURLWithPath: file + ".png"))
    guard let bitmap = NSBitmapImageRep(data: bytes),
          let image = bitmap.cgImage, size.width >= 960, size.height >= 540 else {
        throw Failure("missing or undersized capture")
    }
    let scale = CGFloat(image.width) / size.width
    guard (scale == 1 || scale == 2), abs(CGFloat(image.height) - scale * size.height) < 2,
          let body = image.cropping(to: CGRect(x: 12 * scale, y: 56 * scale,
             width: (size.width - 24) * scale, height: (size.height - 68) * scale)) else {
        throw Failure("capture dimensions differ from window")
    }
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.recognitionLanguages = ["en-US"]
    try VNImageRequestHandler(cgImage: body, options: [:]).perform([request])
    let text = (request.results ?? []).sorted { $0.boundingBox.midY > $1.boundingBox.midY }
        .compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\n")
    try text.write(toFile: file + ".txt", atomically: true, encoding: .utf8)
    return text
}

func window(_ pid: pid_t) throws -> (Int, CGSize) {
    let options: CGWindowListOption = [.optionOnScreenOnly, .excludeDesktopElements]
    let windows = CGWindowListCopyWindowInfo(options, kCGNullWindowID) as? [[String: Any]]
    guard let info = windows?.first(where: {
        $0[kCGWindowOwnerPID as String] as? Int32 == pid && $0[kCGWindowLayer as String] as? Int == 0
    }), let id = info[kCGWindowNumber as String] as? Int,
        let bounds = info[kCGWindowBounds as String] as? [String: CGFloat],
        let width = bounds["Width"], let height = bounds["Height"] else {
        throw Failure("no on-screen application window")
    }
    return (id, CGSize(width: width, height: height))
}

func attribute(_ element: AXUIElement, _ key: String) -> CFTypeRef? {
    var value: CFTypeRef?
    guard AXUIElementCopyAttributeValue(element, key as CFString, &value) == .success else { return nil }
    return value
}

func accessibleText(_ node: AXUIElement, inPage: Bool = false, depth: Int = 0) -> [String] {
    if depth > 32 { return [] }
    let role = attribute(node, kAXRoleAttribute) as? String
    if inPage && role == "AXStaticText" {
        return [attribute(node, kAXValueAttribute) as? String ?? ""]
    }
    if inPage && role == "AXButton" {
        let label = [kAXDescriptionAttribute, kAXTitleAttribute]
            .compactMap { attribute(node, $0) as? String }.first { !$0.isEmpty } ?? ""
        // WebKit exposes the accessible name, which repeats the form title.
        if required.contains(where: { label == "Choose " + $0 }) { return ["Choose"] }
        return [label]
    }
    let children = attribute(node, kAXChildrenAttribute) as? [AXUIElement] ?? []
    return children.flatMap { accessibleText($0, inPage: inPage || role == "AXWebArea", depth: depth + 1) }
}

func checkLaunch(_ name: String) throws -> CGSize {
    try command("/usr/bin/open", ["-n", bundle.path])
    var launched: NSRunningApplication?
    try wait(15) {
        launched = NSRunningApplication.runningApplications(withBundleIdentifier: identifier).first {
            $0.bundleURL?.resolvingSymlinksInPath().path == bundle.path && $0.isFinishedLaunching
        }
        return launched != nil
    }
    guard let app = launched else { throw Failure("application did not launch") }
    defer { if !app.isTerminated { app.forceTerminate() } }
    let deadline = Date().addingTimeInterval(10)
    try wait(12) { app.isTerminated || Date() >= deadline }
    var directory: ObjCBool = false
    guard !app.isTerminated, FileManager.default.fileExists(atPath: data, isDirectory: &directory),
          directory.boolValue else { throw Failure("early exit or no WebKit data directory") }

    let pid = app.processIdentifier
    let (id, size) = try window(pid)
    var imageText = try capture(id, size, name)
    guard !normalized(imageText).isEmpty else { throw Failure("blank release window") }
    let ax = AXUIElementCreateApplication(pid)
    let windows = attribute(ax, kAXWindowsAttribute) as? [AXUIElement]
    let page = windows?.first.map { accessibleText($0).joined(separator: "\n") } ?? ""
    try page.write(toFile: prefix + "-" + name + "-ax.txt", atomically: true, encoding: .utf8)
    let route: String
    if let main = windows?.first, attribute(main, kAXTitleAttribute) as? String == title,
       matches(page) {
        route = "Accessibility"
    } else {
        let process = "first application process whose unix id is \(pid)"
        let script = "tell application \"System Events\" to get name of front window of (\(process))"
        guard try command("/usr/bin/osascript", ["-e", script]) == title else { throw Failure("wrong title") }
        // Five cards extend below the initial viewport. Keep the original
        // capture, then require the complete page in a single zoomed capture.
        if required.contains("Choose") {
            for step in 1...3 {
                if matches(imageText) { break }
                guard app.isActive else { throw Failure("release window lost focus") }
                let zoom = "tell application \"System Events\" to tell (\(process)) to keystroke \"-\" using command down"
                try command("/usr/bin/osascript", ["-e", zoom])
                RunLoop.current.run(until: Date().addingTimeInterval(0.5))
                imageText = try capture(id, size, name + "-zoom-\(step)")
            }
        }
        guard matches(imageText) else { throw Failure("wrong or missing release content") }
        route = "System Events and screenshot text"
    }
    let result = "\(name) \(title), pid \(pid), \(size), \(route), \(data)"
    print(result)
    try result.write(toFile: prefix + "-" + name + "-window.txt", atomically: true, encoding: .utf8)
    guard app.terminate() else { throw Failure("could not quit") }
    try wait(10) { app.isTerminated }
    return size
}

func checkBlank(_ size: CGSize) throws {
    let style: NSWindow.StyleMask = [.titled, .closable, .miniaturizable, .resizable]
    let rect = NSWindow.contentRect(forFrameRect: NSRect(origin: .zero, size: size), styleMask: style)
    let blank = NSWindow(contentRect: rect, styleMask: style, backing: .buffered, defer: false)
    blank.title = title
    let web = WKWebView(frame: rect)
    blank.contentView = web
    blank.center()
    blank.makeKeyAndOrderFront(nil)
    NSApp.activate(ignoringOtherApps: true)
    web.loadHTMLString("<!doctype html><title>Practice Exam</title><body></body>", baseURL: nil)
    try wait(15) { !web.isLoading && web.title == title && blank.isVisible }
    RunLoop.current.run(until: Date().addingTimeInterval(1))
    let text = try capture(blank.windowNumber, size, "blank")
    guard !matches(text), normalized(text).isEmpty else { throw Failure("blank window passed or contained text") }
    print("Blank WKWebView rejected")
    blank.orderOut(nil)
}

#if TEST_MATCHER
// Exercise the same comparison on the Mac runner even before any forms ship.
let samples = try JSONDecoder().decode([String].self, from: FileHandle.standardInput.readDataToEndOfFile())
for sample in samples { print(matches(sample)) }
#else
do {
    NSApplication.shared.setActivationPolicy(.regular)
    NSApplication.shared.finishLaunching()
    guard Bundle(url: bundle)?.bundleIdentifier == identifier,
          NSRunningApplication.runningApplications(withBundleIdentifier: identifier).isEmpty else {
        throw Failure("wrong identifier or another instance running")
    }
    if prefix.hasSuffix("/dmg") && FileManager.default.fileExists(atPath: data) {
        throw Failure("existing release profile on runner")
    }
    let size = try checkLaunch("launch")
    try checkBlank(size)
    _ = try checkLaunch("relaunch")
} catch {
    print("macOS launch verification failed: \(error)")
    exit(1)
}
#endif
