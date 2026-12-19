import SwiftUI
import PDFConverterCore

/// 参数选项视图 - 根据 `selectedType` 动态显示不同参数
///
/// v0.4.9 改进：
/// - 用 `.controlSize(.regular)` 统一控件大小
/// - 标签自适应宽度，长参数不截断
/// - 简化压缩档位选择（去掉 /screen 等冗余后缀）
struct ConversionOptionsView: View {
    @EnvironmentObject private var viewModel: AppViewModel
    let onReset: () -> Void

    var body: some View {
        GroupBox {
            VStack(alignment: .leading, spacing: 12) {
                header

                switch viewModel.selectedType.category {
                case .pdfToImage:
                    parameterRow(label: L10n.text("param.dpi")) {
                        Text("\(Int(viewModel.parameters.dpi))")
                            .font(.body.monospacedDigit())
                            .frame(width: 56, alignment: .trailing)
                        Stepper("", value: $viewModel.parameters.dpi, in: 72...600, step: 25)
                            .labelsHidden()
                    }

                case .imageToPDF, .merge, .split:
                    Text(L10n.text("options.noParams"))
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .padding(.vertical, 4)

                case .pdfToText:
                    Text(L10n.text("options.pageRangeSoon"))
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .padding(.vertical, 4)

                case .officeToPDF, .pdfToOffice:
                    if viewModel.isBackendAvailable(for: viewModel.selectedType) {
                        Label(L10n.text("options.officeFallback"),
                              systemImage: "checkmark.circle.fill")
                            .font(.caption)
                            .foregroundStyle(.green)
                    } else {
                        officeInstallHint
                    }

                case .compress:
                    parameterRow(label: L10n.text("param.compressionLevel")) {
                        Picker("", selection: $viewModel.parameters.compressionLevel) {
                            Text(L10n.text("ocr.screen")).tag("screen")
                            Text(L10n.text("ocr.ebook")).tag("ebook")
                            Text(L10n.text("ocr.print")).tag("printer")
                            Text(L10n.text("ocr.prepress")).tag("prepress")
                        }
                        .labelsHidden()
                        .pickerStyle(.menu)
                        .frame(maxWidth: 160)
                    }

                case .rotate:
                    parameterRow(label: L10n.text("param.rotationDegrees")) {
                        Picker("", selection: $viewModel.parameters.rotationDegrees) {
                            Text("90°").tag(90)
                            Text("180°").tag(180)
                            Text("270°").tag(270)
                        }
                        .labelsHidden()
                        .pickerStyle(.segmented)
                        .frame(maxWidth: 220)
                    }

                case .watermark:
                    parameterRow(label: L10n.text("param.watermarkText")) {
                        TextField("", text: Binding(
                            get: { viewModel.parameters.watermarkText ?? "" },
                            set: { viewModel.parameters.watermarkText = $0.isEmpty ? nil : $0 }
                        ))
                        .textFieldStyle(.roundedBorder)
                        .frame(maxWidth: 220)
                    }

                case .encrypt, .decrypt:
                    parameterRow(label: L10n.text("param.password")) {
                        SecureField("", text: Binding(
                            get: { viewModel.parameters.password ?? "" },
                            set: { viewModel.parameters.password = $0.isEmpty ? nil : $0 }
                        ))
                        .textFieldStyle(.roundedBorder)
                        .frame(maxWidth: 220)
                    }

                case .ocr:
                    parameterRow(label: L10n.text("param.ocrLanguages")) {
                        TextField("chi_sim+eng", text: Binding(
                            get: { viewModel.parameters.ocrLanguages.joined(separator: "+") },
                            set: {
                                viewModel.parameters.ocrLanguages = $0
                                    .split(separator: "+")
                                    .map { String($0).trimmingCharacters(in: .whitespaces) }
                                    .filter { !$0.isEmpty }
                            }
                        ))
                        .textFieldStyle(.roundedBorder)
                        .frame(maxWidth: 160)
                    }

                case .pageManage:
                    VStack(alignment: .leading, spacing: 8) {
                        parameterRow(label: L10n.text(viewModel.selectedType == .reorderPages
                                                       ? "param.pageOrder"
                                                       : "param.pageSelection")) {
                            TextField("", text: Binding(
                                get: {
                                    viewModel.selectedType == .reorderPages
                                        ? (viewModel.parameters.pageOrder ?? "")
                                        : (viewModel.parameters.pageSelection ?? "")
                                },
                                set: { newValue in
                                    if viewModel.selectedType == .reorderPages {
                                        viewModel.parameters.pageOrder = newValue.isEmpty ? nil : newValue
                                    } else {
                                        viewModel.parameters.pageSelection = newValue.isEmpty ? nil : newValue
                                    }
                                }
                            ))
                            .textFieldStyle(.roundedBorder)
                            .frame(maxWidth: 220)
                        }
                        Text(L10n.text("options.pageManageHint"))
                            .font(.caption2)
                            .foregroundStyle(.secondary)
                    }

                case .sign:
                    VStack(alignment: .leading, spacing: 8) {
                        parameterRow(label: L10n.text("param.signMode")) {
                            Picker("", selection: $viewModel.parameters.signMode) {
                                Text(L10n.text("param.signMode.image")).tag("image")
                                Text(L10n.text("param.signMode.text")).tag("text")
                            }
                            .labelsHidden()
                            .pickerStyle(.segmented)
                            .frame(maxWidth: 220)
                        }

                        if viewModel.parameters.signMode == "image" {
                            parameterRow(label: L10n.text("param.signImage")) {
                                HStack(spacing: 6) {
                                    Text(viewModel.signatureImageName ?? L10n.text("param.signImage.ph"))
                                        .font(.caption)
                                        .lineLimit(1)
                                        .truncationMode(.middle)
                                    Button(L10n.text("action.choose")) {
                                        viewModel.pickSignatureImage()
                                    }
                                    .controlSize(.small)
                                }
                            }
                        } else {
                            parameterRow(label: L10n.text("param.signText")) {
                                TextField("", text: Binding(
                                    get: { viewModel.parameters.signText ?? "" },
                                    set: { viewModel.parameters.signText = $0.isEmpty ? nil : $0 }
                                ))
                                .textFieldStyle(.roundedBorder)
                                .frame(maxWidth: 220)
                            }
                        }

                        parameterRow(label: L10n.text("param.signerName")) {
                            TextField("", text: Binding(
                                get: { viewModel.parameters.signerName ?? "" },
                                set: { viewModel.parameters.signerName = $0.isEmpty ? nil : $0 }
                            ))
                            .textFieldStyle(.roundedBorder)
                            .frame(maxWidth: 220)
                        }

                        parameterRow(label: L10n.text("param.signDate")) {
                            TextField("", text: Binding(
                                get: { viewModel.parameters.signDate ?? "" },
                                set: { viewModel.parameters.signDate = $0.isEmpty ? nil : $0 }
                            ))
                            .textFieldStyle(.roundedBorder)
                            .frame(maxWidth: 160)
                        }

                        parameterRow(label: L10n.text("param.signPage")) {
                            Text("\(viewModel.parameters.signPage)")
                                .font(.body.monospacedDigit())
                                .frame(width: 40, alignment: .trailing)
                            Stepper("", value: $viewModel.parameters.signPage, in: 0...9999)
                                .labelsHidden()
                        }

                        parameterRow(label: L10n.text("param.signPosition")) {
                            Picker("", selection: $viewModel.parameters.signPosition) {
                                Text(L10n.text("param.signPosition.br")).tag("br")
                                Text(L10n.text("param.signPosition.bl")).tag("bl")
                                Text(L10n.text("param.signPosition.tr")).tag("tr")
                                Text(L10n.text("param.signPosition.tl")).tag("tl")
                            }
                            .labelsHidden()
                            .pickerStyle(.menu)
                            .frame(maxWidth: 160)
                        }
                    }

                case .htmlToPDF:
                    Text(L10n.text("html.localHint"))
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .padding(.vertical, 4)

                case .ai:
                    VStack(alignment: .leading, spacing: 8) {
                        parameterRow(label: L10n.text("param.aiTargetLanguage")) {
                            Picker("", selection: $viewModel.parameters.aiTargetLanguage) {
                                Text(L10n.text("ocr.lang.zhHans")).tag(L10n.text("ocr.lang.zhHans"))
                                Text("English").tag("English")
                                Text(L10n.text("ocr.lang.ja")).tag(L10n.text("ocr.lang.ja"))
                            }
                            .labelsHidden()
                            .disabled(viewModel.selectedType != .pdfAITranslate)
                            .frame(maxWidth: 160)
                        }
                        parameterRow(label: L10n.text("param.aiMaxInputChars")) {
                            Text("\(viewModel.parameters.aiMaxInputChars)")
                                .font(.body.monospacedDigit())
                                .frame(width: 60, alignment: .trailing)
                            Stepper("", value: $viewModel.parameters.aiMaxInputChars, in: 2000...50000, step: 1000)
                                .labelsHidden()
                        }
                        parameterRow(label: L10n.text("param.aiCustomInstruction")) {
                            TextField("", text: Binding(
                                get: { viewModel.parameters.aiCustomInstruction ?? "" },
                                set: { viewModel.parameters.aiCustomInstruction = $0.isEmpty ? nil : $0 }
                            ))
                            .textFieldStyle(.roundedBorder)
                            .frame(maxWidth: 220)
                        }
                        Text(L10n.text("ai.networkWarning"))
                            .font(.caption2)
                            .foregroundStyle(.secondary)
                    }
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.horizontal, 12)
            .padding(.vertical, 12)
        }
    }

    private var header: some View {
        HStack {
            Text(L10n.text("section.parameters"))
                .font(.headline)
            Spacer()
            Button {
                onReset()
            } label: {
                Label(L10n.text("action.reset"), systemImage: "arrow.counterclockwise")
                    .labelStyle(.titleAndIcon)
                    .font(.caption)
            }
            .buttonStyle(.borderless)
            .help(L10n.text("tip.resetParams"))
        }
    }

    @ViewBuilder
    private var officeInstallHint: some View {
        VStack(alignment: .leading, spacing: 6) {
            Label(L10n.text("office.backendMissing"), systemImage: "exclamationmark.triangle.fill")
                .font(.caption.bold())
                .foregroundStyle(.orange)
            Text(L10n.text("office.installHint"))
                .font(.caption2)
                .foregroundStyle(.secondary)
            VStack(alignment: .leading, spacing: 2) {
                Text(L10n.text("office.msOfficeRecommended"))
                Text("• Apple iWork（Pages/Numbers/Keynote）")
                Text("• LibreOffice：brew install --cask libreoffice")
            }
            .font(.caption2)
            .foregroundStyle(.secondary)
        }
        .padding(10)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(RoundedRectangle(cornerRadius: 8).fill(Color.orange.opacity(0.12)))
    }

    /// v0.4.9: 参数行 - 标签自适应宽度（不固定 frame）
    @ViewBuilder
    private func parameterRow<Content: View>(label: String, @ViewBuilder content: () -> Content) -> some View {
        HStack(alignment: .center, spacing: 12) {
            Text(label)
                .font(.caption)
                .foregroundStyle(.secondary)
                .frame(minWidth: 60, alignment: .leading)
            content()
                .frame(maxWidth: .infinity, alignment: .leading)
        }
    }
}
