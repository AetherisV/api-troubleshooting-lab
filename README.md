# API Troubleshooting Lab

A small command-line tool for checking an API URL and explaining its HTTP status.

## Set up

Install the project dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Run

From the project folder, provide the URL you want to check:

```powershell
python -m src.lab.cli https://example.com
```

The checker makes one GET request and prints the HTTP status code with a
plain-language explanation. Network and connection errors are reported in the
terminal.

## Test

Run the tests from the project folder:

```powershell
python -m pytest
```
