**🌐 Idioma da documentação**

<div>
<a href="README.md" title="简体中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">简体中文</a>
<a href="README.zh-TW.md" title="繁體中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">繁體中文</a>
<a href="README.en.md" title="English" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">English</a>
<a href="README.ja.md" title="日本語" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">日本語</a>
<a href="README.ko.md" title="한국어" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">한국어</a>
<a href="README.ru.md" title="Русский" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Русский</a>
<a href="README.fr.md" title="Français" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Français</a>
<a href="README.es.md" title="Español" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Español</a>
<a href="README.de.md" title="Deutsch" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Deutsch</a>
<span title="Português" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #0071e3; border-radius:12px; font-size:12px; font-weight:700; line-height:18px; color:#ffffff; background-color:#0071e3;">Português</span>
<a href="README.it.md" title="Italiano" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Italiano</a>
</div>

# PDF Converter

> [!WARNING]
> **⚠️ Usando v0.6.0 ou anterior? Atualize imediatamente para v0.6.1**
>
> O DMG da v0.5.2 tem um defeito de empacotamento: as ferramentas CLI incluídas
> não iniciam por causa de um caminho incorreto das bibliotecas dinâmicas, o que
> quebra **PDF→imagem, PDF→texto, OCR e compressão** (apenas combinar, dividir
> e criptografar funcionam). v0.6.0 corrige isso.
>
> [⬇️ Baixar v0.6.1](https://github.com/blackjaxx/PDFConverter/releases/latest)

**Conversor de PDF de duas formas: aplicativo desktop nativo para macOS + versão web, 27 tipos de conversão (28 na versão web), disponível offline.**

Arraste um PDF e exporte imagens, texto, Word, Excel, PDF pesquisável, Markdown — a versão desktop funciona inteiramente sem internet.

![Ícone do aplicativo](docs/app-icon-preview.png)

![Interface da versão web](docs/web-ui.png)

[![macOS](https://img.shields.io/badge/macOS-13%2B-0071e3?style=flat)](https://www.apple.com/macos/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/blackjaxx/PDFConverter?style=flat)](https://github.com/blackjaxx/PDFConverter/stargazers)
[![Release](https://img.shields.io/github/v/release/blackjaxx/PDFConverter?label=Release&color=blue)](https://github.com/blackjaxx/PDFConverter/releases)

## Início rápido

**Versão desktop (macOS 13+)**: baixe o `.dmg` em [Releases](https://github.com/blackjaxx/PDFConverter/releases), arraste para `Applications` e então:

```bash
xattr -cr /Applications/PDFConverter.app   # Remover a flag de quarentena do app não assinado
```

**Versão web (qualquer sistema, um único comando)**:

```bash
cd web && docker compose up -d --build
# abrir http://localhost:8000 no navegador
```

A imagem Docker já inclui Poppler / qpdf / Ghostscript / Tesseract / LibreOffice, pronta para uso. Página do projeto: <https://blackjaxx.github.io/PDFConverter/>

<details>
<summary><b>💡 Tamanho da imagem: completa vs slim</b></summary>

A imagem completa traz LibreOffice e Chromium, cobrindo conversão de Office e HTML → PDF. Se você lida só com PDF, use a imagem slim:

```bash
cd web && PDFCONV_DOCKERFILE=Dockerfile.slim docker compose up -d --build
```

| Imagem | Tamanho | Cobertura |
|---|---|---|
| `web/Dockerfile` | 972 MB | Os 27 tipos de conversão |
| `web/Dockerfile.slim` | 323 MB | Sem conversão de Office e HTML → PDF |

Economiza **649 MB** (tamanho medido pela CI, não estimado). A imagem slim dispensa qualquer configuração: os tipos cuja ferramenta falta já são ocultados na interface.

</details>

### API da versão Web

O FastAPI já vem com documentação interativa — disponível assim que o container sobe:

| Endpoint | Conteúdo |
|---|---|
| `http://localhost:8000/docs` | Swagger UI — dá para chamar cada endpoint direto |
| `http://localhost:8000/redoc` | ReDoc (melhor para leitura) |
| `http://localhost:8000/openapi.json` | Especificação OpenAPI (legível por máquina, para outras ferramentas) |

```bash
# Exportar a especificação e ver os endpoints
curl -s http://localhost:8000/openapi.json | python3 -c "import json,sys; print(*json.load(sys.stdin)['paths'], sep='\n')"

# Criar um job de conversão (formulário multipart)
curl -X POST http://localhost:8000/api/jobs \
  -F "files=@input.pdf" \
  -F "type=pdfToPNG" \
  -F 'params={"dpi": "150"}'

# Consultar o status do job e as saídas
curl http://localhost:8000/api/jobs -H "X-Access-Token: <token>"
```

> ⚠️ **Em implantações públicas, defina sempre `PDFCONV_ACCESS_TOKEN`** — do contrário qualquer pessoa pode chamar seu serviço e esgotar seu disco.

## Duas formas

|  | Versão desktop (SwiftUI) | Versão web (FastAPI + Docker) |
|---|---|---|
| Execução | No próprio computador | Servidor / NAS / hospedagem em nuvem |
| Interface | Aplicativo nativo do macOS | Navegador (inclusive celular) |
| Instalação | Baixar o DMG | `docker compose up` |
| Offline | ✅ Totalmente offline | Exige o servidor online |
| Ideal para | Uso pessoal cotidiano | Equipe / compartilhamento por várias pessoas |

A versão web é o porting da arquitetura B/S: os motores de conversão correspondem um a um aos da versão desktop; o PDFKit e o WebKit, exclusivos do macOS, são substituídos por PyMuPDF e Chromium (Playwright) respectivamente. A versão web também é uma PWA e pode ser instalada na tela inicial do celular.

A versão web oferece ainda: fila de tarefas (limite de concorrência, progresso em tempo real via SSE, nova tentativa em caso de falha), painel de parâmetros por tipo (DPI / intervalo de páginas / nível de compressão / tamanho da marca d'água / predefinições de idioma do OCR), comandos de instalação que podem ser copiados quando alguma ferramenta está ausente e autenticação por token de acesso.

![Caixa de ferramentas](docs/web-toolbox.png)

### Variáveis de ambiente comuns da versão web

| Variável | Padrão | Descrição |
|------|------|------|
| `DEEPSEEK_API_KEY` | vazia | Chave do lado do servidor para os recursos de AI (se não for definida, o usuário preenche localmente no frontend) |
| `PDFCONV_ACCESS_TOKEN` | vazia | Quando definida, todas as APIs exigem o token (recomendada para implantações na internet pública) |
| `PDFCONV_UPLOAD_LIMIT_MB` | 100 | Limite de tamanho por upload |
| `PDFCONV_MAX_CONCURRENT` | 2 | Número de tarefas de conversão executadas ao mesmo tempo |

A lista completa de APIs e as recomendações de segurança estão em **[web/README.md](web/README.md)**.

## Matriz de recursos

| Categoria | Tipos suportados | Motor utilizado |
|------|-----------|-----------|
| PDF → imagem | PNG / JPEG / TIFF | Poppler (pdftoppm) |
| Imagem → PDF | PNG / JPEG → PDF | PDFKit (nativo do sistema) |
| PDF → texto | Extração de texto puro | Poppler (pdftotext) |
| Office → PDF | Word / Excel / PPT | Degradação inteligente: Microsoft Office → Apple iWork → LibreOffice |
| PDF → Office | Word / Excel | Degradação inteligente: Microsoft Office → Apple iWork → LibreOffice |
| HTML → PDF | Página da web → PDF | WebKit (WKWebView) |
| Operações de página | Mesclar / dividir / girar | PDFKit + qpdf |
| Otimização | Compressão de PDF | Ghostscript |
| Edição | Adicionar marca d'água | PDFKit |
| Segurança | Cifragem / decifragem | qpdf (AES de 256 bits) |
| OCR | PDF pesquisável | Tesseract |
| AI | Resumo / tradução / Markdown | DeepSeek Chat API |

> 💡 Em caso de erro em qualquer recurso, há uma mensagem clara + os detalhes completos do stderr. Ajustes → Ver logs permite consultar os 500 logs mais recentes dentro do App.

> 🌐 **Diferenças nos motores da versão web**: os recursos são os mesmos da tabela acima; entre eles, Imagem→PDF / Mesclar / Girar / Marca d'água são implementados por PyMuPDF
> (em vez do PDFKit exclusivo do macOS), a conversão entre os formatos Office passa uniformemente pelo LibreOffice headless (sem AppleScript no servidor),
> e HTML→PDF usa Chromium (Playwright).

## Ferramentas incluídas (prontas para usar)

O App Bundle e a imagem Docker já vêm com as seguintes ferramentas de CLI, **sem necessidade de instalação adicional**:

| Ferramenta | Origem | Utilização |
|------|------|------|
| `pdftoppm` / `pdftotext` | Poppler | PDF → imagem / texto |
| `qpdf` | Qpdf | Divisão / cifragem / decifragem de PDF |
| `gs` | Ghostscript | Compressão de PDF |
| `tesseract` | Tesseract OCR | PDF de imagem → PDF pesquisável |
| `tessdata/*` | Pacotes de idioma do Tesseract | chi_sim / eng etc. |

Os recursos a seguir **só são necessários quando o usuário os utiliza**; o aplicativo detecta automaticamente e sugere a instalação:

| Dependência | Quando é necessária | Como instalar |
|------|---------|-----------|
| **Microsoft Office 365** | Conversão Office → PDF | Usada automaticamente se já tiver sido adquirida |
| **Apple iWork** (Pages/Numbers/Keynote) | Conversão Office → PDF | Já vem com o sistema ou download gratuito na App Store |
| **LibreOffice** | Quando nenhum dos dois acima estiver instalado | `brew install --cask libreoffice` |
| **Chave da API DeepSeek** | Resumo / tradução / Markdown com AI | Preenchida em "Ajustes → DeepSeek" |

> 💡 **A conversão de documentos Office usa degradação inteligente**: primeiro o Microsoft Office → depois o Apple iWork → por último o LibreOffice. A grande maioria dos usuários não precisa instalar o LibreOffice.

## Desempenho

Os concorrentes publicam números (o Stirling-PDF destaca o consumo de memória); este projeto não tinha benchmark algum, então não havia resposta para "quantos segundos por página" nem "quanto de memória". Agora há um benchmark reproduzível:

```bash
Scripts/bench.sh          # execução completa (10 páginas + 100 páginas)
```

| Benchmark | 10 páginas | 100 páginas | Memória de pico (10 / 100 páginas) | Ferramenta |
|---|---|---|---|---|
| PDF → PNG | 2.38s | 22.62s | 69 / 80 MB | `pdftoppm` |
| Compressão (preset ebook) | 0.28s | 2.05s | 34 / 77 MB | `gs` |
| Linearização | 0.03s | 0.04s | 5 / 6 MB | `qpdf` |
| OCR PDF pesquisável | 15.30s | não medido¹ | 128 MB | `pdftoppm` + `tesseract` |

> Ambiente: runner macOS do GitHub Actions (macOS 24.6 / arm64 / 3 núcleos). O tempo cresce **quase linearmente** com as páginas (×10 páginas → ×9.5 tempo).
> **O OCR é o gargalo disparado**: dos 15.30s, a rasterização responde por só 2.26s e o Tesseract página a página por 13.04s.
> ¹ O OCR é medido só na amostra de 10 páginas: 100 páginas levam mais de dois minutos, demais para toda execução da CI.
> "taxa de compressão de 100%" não é bug: a amostra é um scan (um JPEG por página), então o Ghostscript não tem mais o que comprimir — ele só reempacota. A CI refaz a medição a cada execução e guarda a tabela como artefato, dá para acompanhar a evolução.

## Idioma da interface

Depois de alterar ou adicionar uma tradução, verifique a consistência das chaves e dos marcadores nos 11 arquivos de idioma:

```bash
python3 Scripts/verify_strings.py
```

A landing page (`lang/*.js` — 11 pacotes de idioma × 111 entradas) é um recurso separado e tem seu próprio verificador. Ele verifica o conjunto e a ordem das chaves, chaves duplicadas, valores vazios, a consistência de URLs e marcadores, além da terminologia `AI` (as grafias isoladas `KI` / `IA` são rejeitadas):

```bash
python3 Scripts/verify_lang_js.py
```

A versão web (`web/static/lang/*.js` — 11 pacotes de idioma × 139 entradas) é verificada por outro script:

```bash
python3 Scripts/verify_web_lang.py
```

Verifique de uma só vez os três conjuntos de recursos (versão desktop / landing page / versão web) e o layout dos produtos do Xcode:

```bash
Scripts/verify_all.sh
```

Todos esses scripts terminam com o código de saída `0` em caso de sucesso; consulte [docs/TERMINOLOGY.md](docs/TERMINOLOGY.md) para a base terminológica compartilhada.

O aplicativo de desktop oferece **11 idiomas de interface**. Troque a qualquer momento em *Configurações → Idioma da interface* — a interface é atualizada na hora, sem reiniciar.

简体中文 · 繁體中文 · English · 日本語 · 한국어 · Русский · Français · Español · Deutsch · Português · Italiano

A escolha é salva localmente e restaurada na próxima execução. Sem escolha explícita, o app segue o idioma do sistema (distingue automaticamente chinês simplificado e tradicional). Todos os textos ficam em `PDFConverter/Resources/*.lproj/Localizable.strings` — 125 entradas por idioma. PRs que adicionem ou corrijam traduções são bem-vindos.

## Requisitos de sistema

| Item | Versão mínima | Versão recomendada |
|------|---------|-----------|
| Sistema operacional | macOS 13.0 Ventura | macOS 14 Sonoma ou mais recente |
| Arquitetura | Apple Silicon (M1/M2/M3/M4) | Igual à anterior |
| Memória | 2 GB de RAM | 4 GB+ |
| Espaço em disco | 500 MB | 1 GB (inclui os pacotes de idioma do OCR) |
| Rede | Necessária apenas para os recursos de AI (API DeepSeek) | — |

> ⚠️ **A Release atual suporta apenas Apple Silicon (arm64)**. Usuários de Mac com Intel precisam compilar localmente (veja "Compilando a partir do código-fonte" abaixo).

## Privacidade e permissões

| Recurso | Precisa de rede |
|------|------------|
| PDF / imagem / texto / OCR / Office / operações de página / compressão / cifragem | ❌ Totalmente offline |
| Resumo / tradução / Markdown com AI | ✅ Precisa de internet (chama a API DeepSeek) |

O aplicativo em si **não acessa a internet de forma proativa** (exceto nos recursos de AI) e não possui nenhuma telemetria ou coleta de dados. Os recursos de AI **não enviam o PDF original**, apenas o texto puro extraído.

| Permissão | Finalidade |
|------|------|
| **Leitura/escrita de arquivos** (autorização do usuário) | Selecionar o PDF / a imagem de entrada e a pasta de saída |
| **Acesso à rede (saída)** | Apenas os recursos de AI acessam a API DeepSeek |
| **Acesso ao Keychain** | Armazenar a chave da API DeepSeek |
| **Execução de ferramentas auxiliares** | Invocar as CLIs do Bundle (pdftoppm / qpdf etc.) |

O aplicativo **não utiliza sandbox** (a sandbox é desativada para permitir a execução das ferramentas de CLI incluídas). Se você tiver preocupações com a segurança, prefira baixar o DMG apenas do Release oficial e não execute versões de procedência desconhecida.

## Perguntas frequentes

**P: Ao abrir após o download aparece "não é possível verificar o desenvolvedor"?**
R: Porque o aplicativo não foi assinado pela Apple. Execute o comando `xattr -cr` acima para remover a marca de quarentena.

**P: A conversão de documentos Office apresenta o erro "LibreOffice não encontrado"?**
R: Isso significa que o sistema não possui nenhum dos três: Microsoft Office, iWork ou LibreOffice. Basta instalar um deles.

**P: O resultado da conversão por OCR sai com caracteres corrompidos?**
R: Verifique o parâmetro de idioma do OCR nas configurações. Use `chi_sim` para chinês simplificado, `chi_tra` para tradicional, `eng` para inglês e una vários idiomas com `+` (por exemplo, `chi_sim+eng`).

**P: Os recursos de AI não funcionam?**
R: É preciso configurar a chave da API em "Ajustes → DeepSeek". Endereço para solicitar a chave: https://platform.deepseek.com/api_keys

**P: O aplicativo apresenta erro na abertura ou encerra inesperadamente?**
R: Abra "Ajustes → Logs de depuração → Ver logs" para ver os erros recentes ou filtre pelo subsystem `com.local.pdfconverter` no Console.app do macOS.

## Compilando a partir do código-fonte

> ⚠️ **As ferramentas de CLI precisam ser instaladas antes de executar a partir do código-fonte**. `Resources/tools/` contém no repositório apenas um arquivo README
> placeholder — os binários reais das ferramentas são empacotados no App pela `Scripts/bundle-tools.sh` quando o CI publica o DMG.
> Se você clonar e executar diretamente, o App não terá ferramentas incluídas; e, se a máquina também não as tiver instalado pelo Homebrew,
> a inicialização exibirá "algumas ferramentas não estão instaladas" e recursos como PDF → imagem / texto, compressão, cifragem, OCR etc. vão
> relatar o erro "ferramenta local não encontrada". Esse é o comportamento esperado, não é um Bug.

```bash
# 1. Instalar as dependências de desenvolvimento (necessário ao executar a partir do código)
brew install poppler qpdf ghostscript tesseract
# (opcional) a conversão de Office precisa do LibreOffice, mas o OfficeAutomationEngine
# tentará primeiro uma instalação existente do Microsoft Office ou Apple iWork
brew install --cask libreoffice

# 2. Abrir o projeto
open PDFConverter.xcodeproj
# Xcode → Product → Run (Cmd+R)

# 3. Executar os testes unitários do pacote Core
cd Packages/PDFConverterCore && swift test

# 4. Empacotar o DMG (local)
./Scripts/bundle-tools.sh && ./Scripts/package-dmg.sh
```

## Arquitetura do projeto

Este é um projeto de código aberto voltado para **estudo e desenvolvimento adicional**, com design claro e comentários detalhados, adequado para quem está começando com Swift / SwiftUI e quer entender a arquitetura completa de um aplicativo macOS.

```
**Arquitetura em camadas**: uma camada de app SwiftUI (`PDFConverter`) sobre um núcleo Swift Package (`PDFConverterCore`), que aciona as ferramentas CLI e o framework PDFKit do sistema. O diagrama completo está em [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
```

**A abstração central é o motor plugável**: para adicionar um novo tipo de conversão, basta implementar um `ConversionEngine` e registrá-lo no `EngineRegistry`, sem alterar o código existente.

### Navegação no código (guia para iniciantes)

| Passo | Arquivo | Objetivo de aprendizagem |
|------|------|---------|
| 1 | `Packages/PDFConverterCore/.../ConversionType.swift` | Compreender o desenho das enumerações de tipos e categorias de conversão |
| 2 | `Packages/PDFConverterCore/.../ConversionEngine.swift` | Compreender o protocolo principal: Context, Result, Error |
| 3 | `Packages/PDFConverterCore/.../EngineRegistry.swift` | Compreender a injeção de dependências e o registro de motores |
| 4 | `Packages/PDFConverterCore/.../JobOrchestrator.swift` | Compreender o padrão de agendamento de tarefas com Actor |
| 5 | Escolha um Engine (por exemplo, `PDFKitEngine.swift`) | Compreender a implementação concreta de um motor |
| 6 | `PDFConverter/ViewModels/AppViewModel.swift` | Compreender o padrão MVVM e o gerenciamento do estado da UI |
| 7 | `PDFConverter/Views/ContentView.swift` | Compreender o layout de navegação do SwiftUI |
| 8 | `PDFConverter/Services/AI/AppLLMEngine.swift` | Compreender o fluxo de integração de AI (extração de texto → API → saída) |

Todo o código-fonte contém comentários detalhados em chinês. O diagrama completo do fluxo de dados, a explicação dos caminhos críticos e as 6 ideias centrais de design estão em **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**.

### Distribuição

Basta enviar uma tag Git no formato `v*` para acionar a compilação automática e o upload do DMG pelo GitHub Actions:

```bash
git tag v0.6.0
git push origin v0.6.0
```

Fluxo de compilação: instalar as dependências do Homebrew → empacotar as ferramentas de CLI → `xcodebuild build` → extrair o `.app` → gerar o `.dmg` → enviar para o Release. O workflow está definido em [.github/workflows/release.yml](.github/workflows/release.yml).

## Documentação

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — arquitetura completa, fluxo de dados e ideias de design
- [web/README.md](web/README.md) — lista completa de APIs da versão web e recomendações de segurança
- [CHANGELOG.md](CHANGELOG.md) — registro de alterações de versão

## Feedback

Em caso de falhas de conversão, novas funcionalidades que queira sugerir ou bugs a relatar, abra uma Issue:

- [Relatório de bug](https://github.com/blackjaxx/PDFConverter/issues/new?template=bug-report.md)
- [Sugestão de funcionalidade](https://github.com/blackjaxx/PDFConverter/issues/new?template=feature-request.md)

## Licença

Este projeto é publicado sob a [MIT License](LICENSE), para uso em estudo, pesquisa e desenvolvimento adicional.

As ferramentas de terceiros incluídas, como Poppler, qpdf, Ghostscript, Tesseract etc., devem seguir suas respectivas licenças de código aberto. O LibreOffice não é incluído no DMG; o motor de conversão Office tenta primeiro o Microsoft Office ou o Apple iWork já presentes no sistema e só sugere a instalação do LibreOffice quando nenhum dos dois está disponível.
