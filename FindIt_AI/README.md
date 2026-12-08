# FindIt AI

A beginner-friendly Streamlit Lost & Found application for a university. It stores reports in SQLite and uses TF-IDF + cosine similarity to rank possible text matches.

## Requirements
- Python 3.11, 3.12, or 3.13
- Internet connection for the first package installation

## PyCharm setup (Windows)
1. Open PyCharm and choose **Open**. Select this `FindIt_AI` folder.
2. Open **Terminal** at the bottom of PyCharm.
3. Create a virtual environment:
   ```powershell
   py -3.12 -m venv .venv
   ```
   If Python 3.12 is not installed, use `py -3.11` or `py -3.13`, depending on your installed version.
4. Activate it:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
   If PowerShell blocks activation, use Command Prompt terminal and run:
   ```cmd
   .venv\Scripts\activate.bat
   ```
5. Install packages:
   ```bash
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```
6. Run the app:
   ```bash
   python -m streamlit run app.py
   ```
7. Streamlit will print a local address, normally http://localhost:8501. Open it in your browser.

## First test
1. Go to **Report an Item** and submit a Lost report.
2. Submit a Found report with overlapping words in its name/description/location.
3. Open **AI Matching**, select the lost report, and click **Find possible matches**.
4. Go to **All Reports** to mark a report resolved.

## Files
- `app.py`: Streamlit pages and user interface.
- `database.py`: SQLite setup and report operations.
- `ai_engine.py`: TF-IDF and cosine similarity matching.
- `requirements.txt`: Python dependencies.

The SQLite database file `findit.db` is created automatically next to the Python files when the app first runs. Similarity is a text comparison score, not a probability or proof of ownership.
