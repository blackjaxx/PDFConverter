cask "pdfconverter" do
  version "0.6.1"
  sha256 "3a63e5dfb729c6be97d842764d4720c37de19ffd3964ee5aaabf4069424af090"

  url "https://github.com/blackjaxx/PDFConverter/releases/download/v#{version}/PDFConverter-v#{version}-universal.dmg"
  name "PDF Converter"
  desc "双形态 PDF 转换器：macOS 原生桌面版 + Web 版，27 种转换类型，离线可用"
  homepage "https://github.com/blackjaxx/PDFConverter"

  app "PDFConverter.app"

  # 应用未做 Apple 代码签名（未签名应用需要用户手动清除隔离标记）。
  # 这里在安装后自动执行一次，省去用户手动敲 xattr 的步骤。
  postflight do
    system_command "/usr/bin/xattr",
                  args: ["-cr", "#{appdir}/PDFConverter.app"],
                  must_succeed: false
  end

  zap trash: [
    "~/Library/Preferences/com.local.pdfconverter.plist",
    "~/Library/Application Support/PDFConverter",
    "~/Library/Saved Application State/com.local.pdfconverter.savedState",
  ]

  caveats <<~EOS
    应用未经过 Apple 代码签名与公证，因此首次打开时 macOS 会提示「无法验证开发者」。
    本 cask 已在安装后自动清除隔离标记（等价于手动执行 xattr -cr）。

    应用完全离线运行，只有 AI 功能（摘要 / 翻译 / PDF→Markdown）需要联网；
    AI 支持任意 OpenAI 兼容端点，包括本机 Ollama（本地模型，完全不出网）。

    卸载：brew uninstall --cask pdfconverter
  EOS
end
