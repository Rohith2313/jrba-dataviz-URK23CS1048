# Thenkoodu Kaapi – Data Visualization Developer Assessment

**Student:** Rohith R  
**Register Number:** URK23CS1048  
**College Code:** 777  
**GitHub:** [Rohith2313](https://github.com/Rohith2313)  
**Repository:** [jrba-dataviz-URK23CS1048](https://github.com/Rohith2313/jrba-dataviz-URK23CS1048)

## Live Dashboard

[Open the Thenkoodu Kaapi Interactive Dashboard](https://rohith2313.github.io/jrba-dataviz-URK23CS1048/)

The dashboard provides interactive views of monthly revenue, category performance, and weekday/hour sales patterns, with an outlet filter.

## Project Overview

This project analyses the Thenkoodu Kaapi sales, bills, and weather datasets. It demonstrates data preparation, chart selection, honest and accessible visualization, interactive dashboard development, data storytelling, debugging, and automated testing.

## Technologies

- Python 3.12
- pandas
- Matplotlib
- Plotly
- pytest
- Git and GitHub
- GitHub Actions
- GitHub Pages

## Project Structure

```text
jrba-dataviz-URK23CS1048/
│
├── data/
│   ├── daily_sales.csv
│   ├── weather.csv
│   └── bills.csv
│
├── docs/
│   └── index.html
│
├── out/
│   ├── q1.png ... q5.png
│   ├── bad1.png ... bad3.png
│   ├── fixed1.png ... fixed3.png
│   └── story.png
│
├── tests/
│   ├── test_dv.py
│   └── test_project.py
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── bad_charts.py
├── charts.py
├── redesign.py
├── dashboard.py
├── story.py
├── viz_utils.py
├── requirements.txt
├── README.md
└── BUGS.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/Rohith2313/jrba-dataviz-URK23CS1048.git
cd jrba-dataviz-URK23CS1048
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Project

Run the following five main project commands from the repository root.

| Command | Purpose |
|---|---|
| `python charts.py` | Prepare sales data, calculate business metrics, and generate five analytical charts. |
| `python bad_charts.py` | Generate the original misleading charts for comparison. |
| `python redesign.py` | Generate honest chart redesigns and perform accessibility checks. |
| `python dashboard.py` | Build the interactive Plotly dashboard and write `docs/index.html`. |
| `python story.py` | Generate the annotated monthly category-share data story. |

Run the automated tests:

```bash
python -m pytest -v
```

## Automated Testing

The project contains **31 automated tests** across two test files:

- `tests/test_dv.py` – tests the six visualization helper functions and their edge cases.
- `tests/test_project.py` – tests analytical calculations, dashboard data, HTML generation, and monthly category shares.

The test suite includes exception testing with `pytest.raises` and temporary-file testing with `tmp_path`.

GitHub Actions automatically runs the tests on pushes and pull requests to the `main` branch.

[View GitHub Actions](https://github.com/Rohith2313/jrba-dataviz-URK23CS1048/actions)

## GitHub Pages

The interactive dashboard is published from the `docs/` directory using GitHub Pages.

[View Live Dashboard](https://rohith2313.github.io/jrba-dataviz-URK23CS1048/)

## Task Summary

- **Task 1:** Sales data preparation and five analytical charts.
- **Task 2:** Identification and redesign of misleading charts, including accessibility checks.
- **Task 3:** Interactive Plotly dashboard and monthly category-share story.
- **Task 4:** Six helper-function bug fixes, separate Git commits, and automated unit and integration tests.

## Responsible AI Use

AI assistance was used for technical explanations, code development, debugging, test design, and documentation. Generated suggestions and code were reviewed and tested against the project datasets. The student is responsible for verifying the submitted results and understanding the implementation.