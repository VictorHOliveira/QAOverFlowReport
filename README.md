# QA Overflow Report

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Interactive HTML test report generator. Parses **JUnit XML** (pytest, Jest, Playwright, etc.) and **Robot Framework** output files into a single self-contained dashboard HTML with charts, tables, and filtering.

## Features

- **Multi-format** — JUnit XML (universal) + Robot Framework output.xml
- **Auto-detect** — parser escolhe automaticamente o formato baseado na estrutura do XML
- **Interactive Dashboard** — donut chart, bar chart, histograma de duração
- **Suite & Test Metrics** — tabelas ordenáveis com filtro por status e busca textual
- **Detail View** — accordion expansível com mensagens de erro e tags
- **Dark / Light theme** — escuro por padrão, toggle para claro
- **Single-file HTML** — Chart.js embutido, zero dependências externas
- **Multi-file** — combina vários XMLs num único report
- **CLI** — interface simples por linha de comando

## Usage

Você pode executar de **qualquer diretório**. O script aceita caminhos relativos ou absolutos para localizar os XMLs.

### Sintaxe

```bash
# Caminho relativo (a partir do diretório atual)
python -m qa_overflow_report results.xml -o report.html

# Caminho absoluto
python -m qa_overflow_report C:\Projetos\testes\results.xml -o C:\Reports\report.html

# Múltiplos arquivos
python -m qa_overflow_report junit.xml robot_output.xml -o report.html

# Diretório (escaneia todos .xml dentro)
python -m qa_overflow_report ./reports/ -o report.html

# Forçar tipo de parser
python -m qa_overflow_report output.xml --type robot -o report.html

# Abrir no navegador após gerar
python -m qa_overflow_report results.xml --open
```

### Como o `input` funciona

| Forma | Exemplo | O que acontece |
|---|---|---|
| Arquivo único | `results.xml` | Processa só esse XML |
| Vários arquivos | `a.xml b.xml` | Processa e combina todos num único report |
| Diretório | `./reports/` | Escaneia recursivamente todos `*.xml` da pasta |
| Caminho relativo | `../resultados/output.xml` | Resolve a partir do diretório atual |
| Caminho absoluto | `C:\Projetos\results.xml` | Usa o caminho completo |

## Install

```bash
pip install git+https://github.com/VictorHOliveira/QAOverFlowReport.git
```

Depois use como comando global:

```bash
qa-overflow-report results.xml -o report.html
```

## Output Example

| Section | Content |
|---------|---------|
| **Dashboard** | Total / Pass / Fail / Skip cards, donut chart, bar chart, duration stats |
| **Suite Metrics** | Suite name, status, totals, time |
| **Test Metrics** | Filterable table by status + search by name |
| **Details** | Expandable suites with error messages and tags |

## Supported XML Formats

| Format | Frameworks | Root tag |
|--------|-----------|----------|
| JUnit XML | pytest, Jest, Playwright, Mocha, JUnit, Cypress, Go test | `<testsuites>` / `<testsuite>` |
| Robot Framework | Robot Framework | `<robot>` |

## CLI Options

```
usage: qa-overflow-report [-h] [-o OUTPUT] [-t {auto,junit,robot}] [--open] input [input ...]

positional arguments:
  input                 XML file(s) or directory(ies) to scan

options:
  -h, --help            show this help message and exit
  -o, --output OUTPUT   Output HTML file (default: qa_overflow_report.html)
  -t, --type {auto,junit,robot}
                        Force parser type (default: auto-detect)
  --open                Open the report in default browser after generation
```

## Project Structure

```
qa_overflow_report/
├── __init__.py          # Package metadata
├── __main__.py          # CLI entry point
├── models.py            # Data models (TestCase, TestSuite, TestReport)
├── generator.py         # HTML generator with Chart.js
├── chartjs.min.js       # Chart.js library (embedded)
└── parsers/
    ├── base.py          # Base parser + auto-detection
    ├── junit.py         # JUnit XML parser
    └── robot.py         # Robot Framework output.xml parser
```

## License

[MIT](LICENSE)
