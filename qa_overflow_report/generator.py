from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import TestReport


class ReportGenerator:
    def __init__(self, report: TestReport, input_files: list[str] | None = None):
        self.report = report
        self.input_files = input_files or []

    def generate(self, output_path: str | Path) -> None:
        html = self._build_html()
        Path(output_path).write_text(html, encoding="utf-8")

    def _load_chartjs(self) -> str:
        pkg_dir = Path(__file__).resolve().parent
        chartjs_file = pkg_dir / "chartjs.min.js"
        if chartjs_file.exists():
            return chartjs_file.read_text("utf-8")
        return ""

    def _build_html(self) -> str:
        chartjs = self._load_chartjs()
        data_json = json.dumps(self._serialize_report(), indent=2)
        suite_data_json = json.dumps(self._serialize_suites(), indent=2)
        test_data_json = json.dumps(self._serialize_tests(), indent=2)

        return f"""<!DOCTYPE html>
<html data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>QA Overflow Report</title>
<style>
  :root {{
    --bg-primary: #1a1b2e;
    --bg-secondary: #232540;
    --bg-card: #2a2d4a;
    --bg-hover: #323660;
    --text-primary: #e8e9f0;
    --text-secondary: #9a9cb8;
    --text-muted: #6b6d8a;
    --border: #3a3d5c;
    --green: #22c55e;
    --green-bg: rgba(34,197,94,0.15);
    --red: #ef4444;
    --red-bg: rgba(239,68,68,0.15);
    --yellow: #eab308;
    --yellow-bg: rgba(234,179,8,0.15);
    --orange: #f97316;
    --orange-bg: rgba(249,115,22,0.15);
    --blue: #3b82f6;
    --blue-bg: rgba(59,130,246,0.15);
    --radius: 12px;
    --shadow: 0 4px 24px rgba(0,0,0,0.3);
  }}
  [data-theme="light"] {{
    --bg-primary: #f0f2f5;
    --bg-secondary: #ffffff;
    --bg-card: #ffffff;
    --bg-hover: #e8ecf0;
    --text-primary: #1a1b2e;
    --text-secondary: #5a5d7a;
    --text-muted: #9a9cb8;
    --border: #d0d4dd;
    --shadow: 0 4px 24px rgba(0,0,0,0.08);
  }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background: var(--bg-primary);
    color: var(--text-primary);
    line-height: 1.6;
    transition: background .3s, color .3s;
  }}
  .container {{ max-width: 1400px; margin: 0 auto; padding: 20px; }}
  header {{
    background: var(--bg-secondary);
    border-bottom: 1px solid var(--border);
    padding: 16px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 12px;
    position: sticky;
    top: 0;
    z-index: 100;
    backdrop-filter: blur(8px);
  }}
  header h1 {{
    font-size: 1.4rem;
    font-weight: 700;
    color: var(--text-primary);
    display: flex;
    align-items: center;
    gap: 10px;
  }}
  header h1 span {{
    background: linear-gradient(135deg, var(--blue), #8b5cf6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }}
  .header-meta {{ font-size: 0.85rem; color: var(--text-secondary); }}
  .header-actions {{ display: flex; gap: 8px; align-items: center; }}
  .theme-btn {{
    background: var(--bg-card);
    border: 1px solid var(--border);
    color: var(--text-primary);
    padding: 8px 16px;
    border-radius: 8px;
    cursor: pointer;
    font-size: 0.85rem;
    transition: all .2s;
  }}
  .theme-btn:hover {{ background: var(--bg-hover); }}
  section {{ margin-top: 28px; }}
  section h2 {{
    font-size: 1.3rem;
    font-weight: 600;
    margin-bottom: 16px;
    padding-bottom: 8px;
    border-bottom: 2px solid var(--blue);
    display: inline-block;
  }}
  .cards {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 16px;
    margin-bottom: 24px;
  }}
  .card {{
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px;
    text-align: center;
    box-shadow: var(--shadow);
    transition: transform .2s;
  }}
  .card:hover {{ transform: translateY(-2px); }}
  .card-value {{
    font-size: 2.2rem;
    font-weight: 700;
    line-height: 1.2;
  }}
  .card-label {{
    font-size: 0.85rem;
    color: var(--text-secondary);
    margin-top: 4px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }}
  .card.total .card-value {{ color: var(--blue); }}
  .card.passed .card-value {{ color: var(--green); }}
  .card.failed .card-value {{ color: var(--red); }}
  .card.skipped .card-value {{ color: var(--yellow); }}
  .card.rate .card-value {{ color: var(--green); }}
  .charts-row {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
    gap: 20px;
    margin-bottom: 24px;
  }}
  .chart-box {{
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px;
    box-shadow: var(--shadow);
  }}
  .chart-box h3 {{
    font-size: 0.95rem;
    color: var(--text-secondary);
    margin-bottom: 12px;
    text-align: center;
  }}
  .chart-box canvas {{ max-height: 280px; max-width: 100%; }}
  .stats-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 16px;
    margin-bottom: 24px;
  }}
  .stat-box {{
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px 20px;
    box-shadow: var(--shadow);
  }}
  .stat-box h4 {{
    font-size: 0.85rem;
    color: var(--text-secondary);
    margin-bottom: 8px;
    text-transform: uppercase;
    letter-spacing: 0.3px;
  }}
  .stat-row {{
    display: flex;
    justify-content: space-between;
    padding: 4px 0;
    font-size: 0.9rem;
  }}
  .stat-row .label {{ color: var(--text-secondary); }}
  table {{
    width: 100%;
    border-collapse: collapse;
    background: var(--bg-card);
    border-radius: var(--radius);
    overflow: hidden;
    box-shadow: var(--shadow);
  }}
  th, td {{
    padding: 10px 14px;
    text-align: left;
    border-bottom: 1px solid var(--border);
    font-size: 0.88rem;
  }}
  th {{
    background: var(--bg-secondary);
    color: var(--text-secondary);
    font-weight: 600;
    text-transform: uppercase;
    font-size: 0.78rem;
    letter-spacing: 0.5px;
    border-bottom: 2px solid var(--border);
    cursor: pointer;
    user-select: none;
    white-space: nowrap;
  }}
  th:hover {{ color: var(--text-primary); }}
  tr:hover {{ background: var(--bg-hover); }}
  .badge {{
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.3px;
  }}
  .badge.pass {{ background: var(--green-bg); color: var(--green); }}
  .badge.fail {{ background: var(--red-bg); color: var(--red); }}
  .badge.skip {{ background: var(--yellow-bg); color: var(--yellow); }}
  .badge.error {{ background: var(--orange-bg); color: var(--orange); }}
  .filters {{
    display: flex;
    gap: 12px;
    margin-bottom: 16px;
    flex-wrap: wrap;
  }}
  .filters select, .filters input {{
    background: var(--bg-card);
    border: 1px solid var(--border);
    color: var(--text-primary);
    padding: 8px 14px;
    border-radius: 8px;
    font-size: 0.88rem;
    outline: none;
  }}
  .filters select:focus, .filters input:focus {{
    border-color: var(--blue);
  }}
  .filters input {{ min-width: 200px; }}
  .accordion-item {{
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    margin-bottom: 8px;
    overflow: hidden;
    box-shadow: var(--shadow);
  }}
  .accordion-header {{
    padding: 14px 18px;
    cursor: pointer;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: 600;
    font-size: 0.95rem;
    transition: background .2s;
    user-select: none;
  }}
  .accordion-header:hover {{ background: var(--bg-hover); }}
  .accordion-header .suite-summary {{
    font-size: 0.82rem;
    font-weight: 400;
    color: var(--text-secondary);
    display: flex;
    gap: 12px;
    align-items: center;
  }}
  .accordion-header .arrow {{
    transition: transform .3s;
    font-size: 1.2rem;
    color: var(--text-muted);
  }}
  .accordion-item.open .arrow {{ transform: rotate(180deg); }}
  .accordion-body {{
    max-height: 0;
    overflow: hidden;
    transition: max-height .3s ease;
  }}
  .accordion-item.open .accordion-body {{ max-height: 5000px; }}
  .test-detail {{
    padding: 10px 18px 10px 32px;
    border-top: 1px solid var(--border);
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    font-size: 0.88rem;
  }}
  .test-detail:hover {{ background: var(--bg-hover); }}
  .test-detail .test-name {{ flex: 1; }}
  .test-detail .test-time {{
    color: var(--text-muted);
    white-space: nowrap;
    font-size: 0.82rem;
  }}
  .test-detail .test-msg {{
    font-size: 0.8rem;
    color: var(--red);
    margin-top: 4px;
    word-break: break-word;
    max-height: 60px;
    overflow-y: auto;
  }}
  .test-detail .test-tags {{
    display: flex;
    gap: 4px;
    flex-wrap: wrap;
    margin-top: 4px;
  }}
  .test-detail .test-tags span {{
    background: var(--blue-bg);
    color: var(--blue);
    padding: 1px 8px;
    border-radius: 10px;
    font-size: 0.72rem;
  }}
  .nav-tabs {{
    display: flex;
    gap: 4px;
    margin-bottom: 20px;
    border-bottom: 1px solid var(--border);
    padding-bottom: 0;
  }}
  .nav-tab {{
    padding: 10px 20px;
    cursor: pointer;
    border: none;
    background: none;
    color: var(--text-secondary);
    font-size: 0.9rem;
    font-weight: 500;
    border-bottom: 2px solid transparent;
    transition: all .2s;
  }}
  .nav-tab:hover {{ color: var(--text-primary); }}
  .nav-tab.active {{
    color: var(--blue);
    border-bottom-color: var(--blue);
  }}
  .tab-content {{ display: none; }}
  .tab-content.active {{ display: block; }}
  .msg-cell {{
    max-width: 300px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    color: var(--text-muted);
    font-size: 0.82rem;
  }}
  .msg-cell:hover {{
    overflow: visible;
    white-space: normal;
    background: var(--bg-card);
    position: relative;
    z-index: 1;
    box-shadow: var(--shadow);
    padding: 4px 8px;
    border-radius: 4px;
  }}
  .file-list {{
    font-size: 0.82rem;
    color: var(--text-muted);
    margin-top: 4px;
  }}
  @media (max-width: 768px) {{
    .cards {{ grid-template-columns: repeat(2, 1fr); }}
    .charts-row {{ grid-template-columns: 1fr; }}
    header {{
      flex-direction: column;
      align-items: flex-start;
    }}
    .header-actions {{ width: 100%; justify-content: flex-end; }}
  }}
  ::-webkit-scrollbar {{ width: 6px; }}
  ::-webkit-scrollbar-track {{ background: var(--bg-primary); }}
  ::-webkit-scrollbar-thumb {{ background: var(--border); border-radius: 3px; }}
</style>
</head>
<body>
<header>
  <div>
    <h1>&#9729; <span>QA Overflow Report</span></h1>
    <div class="file-list">{self._escape_html(", ".join(self.input_files) if self.input_files else "")}</div>
  </div>
  <div class="header-actions">
    <span class="header-meta">{self.report.total_tests} tests &middot; {self.report.pass_rate}% pass rate</span>
    <button class="theme-btn" onclick="toggleTheme()">&#9790; Theme</button>
  </div>
</header>
<div class="container">

<nav class="nav-tabs">
  <button class="nav-tab active" data-tab="dashboard" onclick="switchTab('dashboard')">Dashboard</button>
  <button class="nav-tab" data-tab="suites" onclick="switchTab('suites')">Suite Metrics</button>
  <button class="nav-tab" data-tab="tests" onclick="switchTab('tests')">Test Metrics</button>
  <button class="nav-tab" data-tab="details" onclick="switchTab('details')">Details</button>
</nav>

<div id="tab-dashboard" class="tab-content active">
  <div class="cards">
    <div class="card total"><div class="card-value">{self.report.total_tests}</div><div class="card-label">Total Tests</div></div>
    <div class="card passed"><div class="card-value">{self.report.total_passed}</div><div class="card-label">Passed</div></div>
    <div class="card failed"><div class="card-value">{self.report.total_failed}</div><div class="card-label">Failed</div></div>
    <div class="card skipped"><div class="card-value">{self.report.total_skipped}</div><div class="card-label">Skipped</div></div>
    <div class="card rate"><div class="card-value">{self.report.pass_rate}%</div><div class="card-label">Pass Rate</div></div>
  </div>

  <div class="charts-row">
    <div class="chart-box"><h3>Test Status Distribution</h3><canvas id="donutChart"></canvas></div>
    <div class="chart-box"><h3>Pass / Fail per Suite</h3><canvas id="barChart"></canvas></div>
    <div class="chart-box"><h3>Test Duration Distribution</h3><canvas id="histogramChart"></canvas></div>
  </div>

  <div class="stats-grid">
    {self._build_stats_grid()}
  </div>
</div>

<div id="tab-suites" class="tab-content">
  <table>
    <thead><tr>
      <th onclick="sortTable('suites-table',0)">Suite Name</th>
      <th onclick="sortTable('suites-table',1)">Status</th>
      <th onclick="sortTable('suites-table',2)">Total</th>
      <th onclick="sortTable('suites-table',3)">Passed</th>
      <th onclick="sortTable('suites-table',4)">Failed</th>
      <th onclick="sortTable('suites-table',5)">Skipped</th>
      <th onclick="sortTable('suites-table',6)">Errors</th>
      <th onclick="sortTable('suites-table',7)">Time (s)</th>
    </tr></thead>
    <tbody id="suites-table">
      {self._build_suite_rows()}
    </tbody>
  </table>
</div>

<div id="tab-tests" class="tab-content">
  <div class="filters">
    <select id="statusFilter" onchange="filterTests()">
      <option value="ALL">All Status</option>
      <option value="PASS">Passed</option>
      <option value="FAIL">Failed</option>
      <option value="SKIPPED">Skipped</option>
      <option value="ERROR">Error</option>
    </select>
    <input id="searchFilter" type="text" placeholder="Search test name..." oninput="filterTests()">
    <span id="testCount" style="color:var(--text-muted);font-size:0.85rem;align-self:center;"></span>
  </div>
  <table>
    <thead><tr>
      <th onclick="sortTable('tests-table',0)">Suite</th>
      <th onclick="sortTable('tests-table',1)">Test Name</th>
      <th onclick="sortTable('tests-table',2)">Status</th>
      <th onclick="sortTable('tests-table',3)">Time (s)</th>
      <th onclick="sortTable('tests-table',4)">Message</th>
    </tr></thead>
    <tbody id="tests-table">
      {self._build_test_rows()}
    </tbody>
  </table>
</div>

<div id="tab-details" class="tab-content">
  {self._build_details()}
</div>

</div>

<script>
{chartjs}
var REPORT_DATA = {data_json};
var SUITE_DATA = {suite_data_json};
var TEST_DATA = {test_data_json};
</script>
<script>
function toggleTheme() {{
  var html = document.documentElement;
  var current = html.getAttribute('data-theme');
  html.setAttribute('data-theme', current === 'dark' ? 'light' : 'dark');
}}
function switchTab(name) {{
  document.querySelectorAll('.tab-content').forEach(function(t) {{ t.classList.remove('active'); }});
  document.querySelectorAll('.nav-tab').forEach(function(t) {{ t.classList.remove('active'); }});
  document.getElementById('tab-' + name).classList.add('active');
  document.querySelector('[data-tab="' + name + '"]').classList.add('active');
  if (typeof renderCharts === 'function' && (name === 'dashboard')) {{
    setTimeout(renderCharts, 100);
  }}
}}
function filterTests() {{
  var statusFilter = document.getElementById('statusFilter').value;
  var searchFilter = document.getElementById('searchFilter').value.toLowerCase();
  var rows = document.querySelectorAll('#tests-table tr');
  var count = 0;
  rows.forEach(function(row) {{
    var status = row.getAttribute('data-status') || '';
    var name = (row.getAttribute('data-name') || '').toLowerCase();
    var statusMatch = statusFilter === 'ALL' || status === statusFilter;
    var searchMatch = name.indexOf(searchFilter) !== -1;
    if (statusMatch && searchMatch) {{
      row.style.display = '';
      count++;
    }} else {{
      row.style.display = 'none';
    }}
  }});
  document.getElementById('testCount').textContent = count + ' tests shown';
}}
function sortTable(tableId, col) {{
  var tbody = document.getElementById(tableId);
  var rows = Array.from(tbody.querySelectorAll('tr'));
  var dir = tbody.getAttribute('data-sort-dir') || 'asc';
  var prevCol = parseInt(tbody.getAttribute('data-sort-col') || '-1');
  if (prevCol === col) {{
    dir = dir === 'asc' ? 'desc' : 'asc';
  }} else {{
    dir = 'asc';
  }}
  tbody.setAttribute('data-sort-col', col);
  tbody.setAttribute('data-sort-dir', dir);
  rows.sort(function(a, b) {{
    var aVal = a.cells[col] ? a.cells[col].textContent.trim() : '';
    var bVal = b.cells[col] ? b.cells[col].textContent.trim() : '';
    var aNum = parseFloat(aVal);
    var bNum = parseFloat(bVal);
    if (!isNaN(aNum) && !isNaN(bNum)) {{
      return dir === 'asc' ? aNum - bNum : bNum - aNum;
    }}
    return dir === 'asc' ? aVal.localeCompare(bVal) : bVal.localeCompare(aVal);
  }});
  rows.forEach(function(row) {{ tbody.appendChild(row); }});
}}
function toggleSuite(id) {{
  var item = document.getElementById('suite-' + id);
  if (item) {{
    item.classList.toggle('open');
  }}
}}
function initAccordion() {{
  document.querySelectorAll('.accordion-item').forEach(function(item, i) {{
    item.id = 'suite-' + i;
    var header = item.querySelector('.accordion-header');
    if (header) {{
      header.onclick = function() {{ toggleSuite(i); }};
    }}
  }});
}}
function renderCharts() {{
  var donutCtx = document.getElementById('donutChart');
  var barCtx = document.getElementById('barChart');
  var histoCtx = document.getElementById('histogramChart');
  if (!donutCtx || !barCtx || !histoCtx) return;

  var passed = REPORT_DATA.total_passed;
  var failed = REPORT_DATA.total_failed;
  var skipped = REPORT_DATA.total_skipped;
  var errors = REPORT_DATA.total_errors;

  new Chart(donutCtx, {{
    type: 'doughnut',
    data: {{
      labels: ['Passed', 'Failed', 'Skipped', 'Errors'],
      datasets: [{{
        data: [passed, failed, skipped, errors],
        backgroundColor: ['#22c55e', '#ef4444', '#eab308', '#f97316'],
        borderWidth: 0,
        hoverOffset: 8
      }}]
    }},
    options: {{
      responsive: true,
      maintainAspectRatio: true,
      cutout: '65%',
      plugins: {{
        legend: {{
          position: 'bottom',
          labels: {{ color: getComputedStyle(document.documentElement).getPropertyValue('--text-secondary').trim(), padding: 16 }}
        }}
      }}
    }}
  }});

  var suiteNames = SUITE_DATA.map(function(s) {{ return s.name.length > 30 ? s.name.substring(0,27)+'...' : s.name; }});
  var suitePassed = SUITE_DATA.map(function(s) {{ return s.passed; }});
  var suiteFailed = SUITE_DATA.map(function(s) {{ return s.failed; }});

  new Chart(barCtx, {{
    type: 'bar',
    data: {{
      labels: suiteNames,
      datasets: [
        {{ label: 'Passed', data: suitePassed, backgroundColor: '#22c55e', borderRadius: 3 }},
        {{ label: 'Failed', data: suiteFailed, backgroundColor: '#ef4444', borderRadius: 3 }}
      ]
    }},
    options: {{
      responsive: true,
      maintainAspectRatio: true,
      scales: {{
        x: {{ stacked: true, grid: {{ color: 'rgba(255,255,255,0.05)' }}, ticks: {{ color: getComputedStyle(document.documentElement).getPropertyValue('--text-muted').trim(), font: {{ size: 10 }} }} }},
        y: {{ stacked: true, beginAtZero: true, grid: {{ color: 'rgba(255,255,255,0.05)' }}, ticks: {{ color: getComputedStyle(document.documentElement).getPropertyValue('--text-muted').trim() }} }}
      }},
      plugins: {{
        legend: {{ labels: {{ color: getComputedStyle(document.documentElement).getPropertyValue('--text-secondary').trim(), padding: 12 }} }}
      }}
    }}
  }});

  var durations = TEST_DATA.map(function(t) {{ return t.time; }}).filter(function(d) {{ return d > 0; }});
  if (durations.length > 0) {{
    var max = Math.ceil(Math.max.apply(null, durations) * 10) / 10;
    var bins = Math.min(20, Math.max(5, Math.ceil(Math.sqrt(durations.length))));
    var binWidth = max / bins;
    var histLabels = [];
    var histData = [];
    for (var i = 0; i < bins; i++) {{
      var lo = (i * binWidth).toFixed(1);
      var hi = ((i + 1) * binWidth).toFixed(1);
      histLabels.push(lo + '-' + hi + 's');
      histData.push(0);
    }}
    durations.forEach(function(d) {{
      var idx = Math.min(Math.floor(d / binWidth), bins - 1);
      histData[idx]++;
    }});

    new Chart(histoCtx, {{
      type: 'bar',
      data: {{
        labels: histLabels,
        datasets: [{{
          label: 'Tests',
          data: histData,
          backgroundColor: '#3b82f6',
          borderRadius: 3
        }}]
      }},
      options: {{
        responsive: true,
        maintainAspectRatio: true,
        scales: {{
          x: {{ grid: {{ color: 'rgba(255,255,255,0.05)' }}, ticks: {{ color: getComputedStyle(document.documentElement).getPropertyValue('--text-muted').trim(), font: {{ size: 9 }} }} }},
          y: {{ beginAtZero: true, grid: {{ color: 'rgba(255,255,255,0.05)' }}, ticks: {{ color: getComputedStyle(document.documentElement).getPropertyValue('--text-muted').trim() }} }}
        }},
        plugins: {{
          legend: {{ display: false }}
        }}
      }}
    }});
  }}
}}
document.addEventListener('DOMContentLoaded', function() {{
  initAccordion();
  renderCharts();
  filterTests();
}});
</script>
</body>
</html>"""

    def _escape_html(self, text: str) -> str:
        return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&#39;")

    def _serialize_report(self) -> dict[str, Any]:
        r = self.report
        return {
            "total_tests": r.total_tests,
            "total_passed": r.total_passed,
            "total_failed": r.total_failed,
            "total_skipped": r.total_skipped,
            "total_errors": r.total_errors,
            "total_time": round(r.total_time, 2),
            "pass_rate": r.pass_rate,
            "start_time": r.start_time,
            "end_time": r.end_time,
        }

    def _serialize_suites(self) -> list[dict[str, Any]]:
        return [
            {
                "name": s.name,
                "status": s.status,
                "tests": s.tests,
                "passed": s.passed,
                "failed": s.failed,
                "skipped": s.skipped,
                "errors": s.errors,
                "time": round(s.time, 2),
            }
            for s in self.report.suites
        ]

    def _serialize_tests(self) -> list[dict[str, Any]]:
        return [
            {
                "suite_name": tc.suite_name,
                "name": tc.name,
                "status": tc.status,
                "time": round(tc.time, 3),
                "message": tc.message[:500] if tc.message else "",
            }
            for tc in self.report.all_test_cases()
        ]

    def _build_stats_grid(self) -> str:
        r = self.report
        times = [tc.time for tc in r.all_test_cases() if tc.time > 0]
        min_t = round(min(times), 2) if times else 0
        max_t = round(max(times), 2) if times else 0
        avg_t = round(sum(times) / len(times), 2) if times else 0

        suite_times = [s.time for s in r.suites if s.time > 0]
        s_min = round(min(suite_times), 2) if suite_times else 0
        s_max = round(max(suite_times), 2) if suite_times else 0
        s_avg = round(sum(suite_times) / len(suite_times), 2) if suite_times else 0

        return f"""
    <div class="stat-box">
      <h4>Test Duration (s)</h4>
      <div class="stat-row"><span class="label">Min</span><span>{min_t}</span></div>
      <div class="stat-row"><span class="label">Max</span><span>{max_t}</span></div>
      <div class="stat-row"><span class="label">Avg</span><span>{avg_t}</span></div>
    </div>
    <div class="stat-box">
      <h4>Suite Duration (s)</h4>
      <div class="stat-row"><span class="label">Min</span><span>{s_min}</span></div>
      <div class="stat-row"><span class="label">Max</span><span>{s_max}</span></div>
      <div class="stat-row"><span class="label">Avg</span><span>{s_avg}</span></div>
    </div>
    <div class="stat-box">
      <h4>Execution Info</h4>
      <div class="stat-row"><span class="label">Total Time</span><span>{round(r.total_time, 2)}s</span></div>
      <div class="stat-row"><span class="label">Start</span><span>{r.start_time or "N/A"}</span></div>
      <div class="stat-row"><span class="label">End</span><span>{r.end_time or "N/A"}</span></div>
    </div>
    <div class="stat-box">
      <h4>Summary</h4>
      <div class="stat-row"><span class="label">Suites</span><span>{len(r.suites)}</span></div>
      <div class="stat-row"><span class="label">Tests</span><span>{r.total_tests}</span></div>
      <div class="stat-row"><span class="label">Pass Rate</span><span>{r.pass_rate}%</span></div>
    </div>"""

    def _build_suite_rows(self) -> str:
        rows = ""
        for s in self.report.suites:
            status_badge = self._status_badge(s.status)
            time_str = f"{s.time:.2f}"
            rows += f"""<tr>
  <td>{self._escape_html(s.name)}</td>
  <td>{status_badge}</td>
  <td>{s.tests}</td>
  <td style="color:var(--green)">{s.passed}</td>
  <td style="color:var(--red)">{s.failed}</td>
  <td style="color:var(--yellow)">{s.skipped}</td>
  <td style="color:var(--orange)">{s.errors}</td>
  <td>{time_str}</td>
</tr>"""
        return rows

    def _build_test_rows(self) -> str:
        rows = ""
        for tc in self.report.all_test_cases():
            status_badge = self._status_badge(tc.status)
            time_str = f"{tc.time:.3f}"
            msg = self._escape_html(tc.message[:200]) if tc.message else ""
            rows += f"""<tr data-status="{tc.status}" data-name="{self._escape_html(tc.name).lower()}">
  <td>{self._escape_html(tc.suite_name)}</td>
  <td>{self._escape_html(tc.name)}</td>
  <td>{status_badge}</td>
  <td>{time_str}</td>
  <td class="msg-cell" title="{self._escape_html(tc.message[:500])}">{msg}</td>
</tr>"""
        return rows

    def _build_details(self) -> str:
        html = ""
        for i, suite in enumerate(self.report.suites):
            status_badge = self._status_badge(suite.status)
            icon = "&#9660;" if suite.status == "FAIL" else "&#9654;"
            html += f"""<div class="accordion-item">
  <div class="accordion-header" onclick="toggleSuite({i})">
    <div>
      <span style="margin-right:8px">{icon}</span>
      {self._escape_html(suite.name)}
      <span class="suite-summary">
        {status_badge}
        <span>{suite.tests} tests</span>
        <span>{suite.time:.2f}s</span>
      </span>
    </div>
    <span class="arrow">&#9660;</span>
  </div>
  <div class="accordion-body">"""
            for tc in suite.test_cases:
                tc_badge = self._status_badge(tc.status)
                msg_html = ""
                if tc.message:
                    msg_html = f'<div class="test-msg">{self._escape_html(tc.message)}</div>'
                tags_html = ""
                if tc.tags:
                    tags_html = '<div class="test-tags">' + "".join(f'<span>{self._escape_html(t)}</span>' for t in tc.tags) + "</div>"
                html += f"""<div class="test-detail">
  <div>
    <div class="test-name">{self._escape_html(tc.name)}</div>
    {msg_html}
    {tags_html}
  </div>
  <div style="text-align:right">
    <div>{tc_badge}</div>
    <div class="test-time">{tc.time:.3f}s</div>
  </div>
</div>"""
            html += "</div></div>"
        return html

    @staticmethod
    def _status_badge(status: str) -> str:
        status_lower = status.lower()
        cls = "pass" if status_lower in ("pass", "passed") else "fail" if status_lower in ("fail", "failed") else "skip" if status_lower == "skipped" else "error"
        return f'<span class="badge {cls}">{status}</span>'
