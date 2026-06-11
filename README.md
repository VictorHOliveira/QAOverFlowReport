# QA Overflow Report

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Gerador de relatórios HTML interativos para testes. Parseia arquivos **JUnit XML** (pytest, Jest, Playwright, etc.) e **Robot Framework** em um único HTML autossuficiente com gráficos, tabelas e filtros.

## Funcionalidades

- **Multiformato** — JUnit XML (universal) + Robot Framework output.xml
- **Auto-detect** — parser escolhe automaticamente o formato baseado na estrutura do XML
- **Dashboard interativo** — gráfico de rosca, gráfico de barras, histograma de duração
- **Métricas de suite & teste** — tabelas ordenáveis com filtro por status e busca textual
- **Detalhes** — accordion expansível com mensagens de erro e tags
- **Tema escuro / claro** — escuro por padrão, toggle para claro
- **HTML único** — Chart.js embutido, zero dependências externas
- **Múltiplos arquivos** — combina vários XMLs num único relatório
- **CLI** — interface simples por linha de comando

## Uso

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
| Vários arquivos | `a.xml b.xml` | Processa e combina todos num único relatório |
| Diretório | `./reports/` | Escaneia recursivamente todos `*.xml` da pasta |
| Caminho relativo | `../resultados/output.xml` | Resolve a partir do diretório atual |
| Caminho absoluto | `C:\Projetos\results.xml` | Usa o caminho completo |

## Instalação

```bash
pip install git+https://github.com/VictorHOliveira/QAOverFlowReport.git
```

Depois use como comando global:

```bash
qa-overflow-report results.xml -o report.html
```

## Exemplo do Output

| Seção | Conteúdo |
|-------|----------|
| **Dashboard** | Cartões de Total / Pass / Fail / Skip, gráfico de rosca, gráfico de barras, estatísticas de duração |
| **Métricas de Suite** | Nome da suite, status, totais, tempo |
| **Métricas de Teste** | Tabela filtrável por status + busca por nome |
| **Detalhes** | Suites expansíveis com mensagens de erro e tags |

## Formatos XML Suportados

| Formato | Frameworks | Tag raiz |
|---------|------------|----------|
| JUnit XML | pytest, Jest, Playwright, Mocha, JUnit, Cypress, Go test | `<testsuites>` / `<testsuite>` |
| Robot Framework | Robot Framework | `<robot>` |

## Opções da CLI

```
usage: qa-overflow-report [-h] [-o OUTPUT] [-t {auto,junit,robot}] [--open] input [input ...]

positional arguments:
  input                 Arquivo(s) XML ou diretório(s) para escanear

options:
  -h, --help            Exibe esta mensagem de ajuda e sai
  -o, --output OUTPUT   Arquivo HTML de saída (padrão: qa_overflow_report.html)
  -t, --type {auto,junit,robot}
                        Força o tipo de parser (padrão: auto-detect)
  --open                Abre o relatório no navegador após a geração
```

## Estrutura do Projeto

```
qa_overflow_report/
├── __init__.py          # Metadados do pacote
├── __main__.py          # Ponto de entrada da CLI
├── models.py            # Modelos de dados (TestCase, TestSuite, TestReport)
├── generator.py         # Gerador HTML com Chart.js
├── chartjs.min.js       # Biblioteca Chart.js (embutida)
└── parsers/
    ├── base.py          # Parser base + auto-detecção
    ├── junit.py         # Parser JUnit XML
    └── robot.py         # Parser Robot Framework output.xml
```

## Licença

[MIT](LICENSE)
