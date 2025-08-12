AgriLink — Hackathon Demo
========================

How to run (one click)

1. unzip the package
2. create a venv and install requirements:
   python -m venv venv
   source venv/bin/activate   (on Windows use `venv\Scripts\activate`)
   pip install -r requirements.txt
3. run
   streamlit run app.py

Demo credentials (preloaded):
 - admin / 1234 (role: admin)
 - farmer1 / 1111 (role: farmer)
 - buyer1 / 2222 (role: buyer)

This demo is offline-first, uses a simple in-memory ledger (ledger.py) and is preloaded with sample products.