# Host-Based Vulnerability Scanner (Nessus API)

## Features
- Scan multiple hosts for vulnerabilities
- Configurable target list and thresholds
- Alerts for high-risk CVEs (CVSS ≥ configurable)
- Automatically exports JSON reports
- Modular and clean project structure

## Setup
1. Update `config/config.json` with your Nessus credentials and targets.
2. Install dependencies:

pip install -r requirements. txt
3. Run the scanner:

python main.py
## Future Improvements
- Support for Qualys / OpenVAS
- Dashboard with Flask or Streamlit
- CSV report export
