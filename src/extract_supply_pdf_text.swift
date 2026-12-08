import Foundation
import PDFKit
for path in CommandLine.arguments.dropFirst() {
    let file = URL(fileURLWithPath: path)
    guard let doc = PDFDocument(url: file) else { fatalError(path) }
    let text = (0..<doc.pageCount).compactMap { doc.page(at: $0)?.string }.joined(separator: "\n")
    try text.write(to: file.deletingPathExtension().appendingPathExtension("txt"), atomically: true, encoding: .utf8)
}
