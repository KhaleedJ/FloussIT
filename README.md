# FloussIT

A budget manager for students, made with Python. Desktop app with a French interface, in Tunisian dinars (TND).

## Features
- Create an account, log in, delete an account
- Add incomes and expenses with a category and an optional detail
- Dashboard: balance, totals, latest transactions
- Full history table
- Manage categories (add, rename, delete)
- Statistics: donut chart by category, biggest expense, average
- Monthly budget with a progress gauge
- TND ↔ FCFA converter (default rate: 1 TND = 196.3 FCFA)

## How to run
1. Install Python 3.
2. Install the libraries:
   ```
   pip install customtkinter pillow
   ```
3. Keep `FloussIT.py` and `floussitnobg.png` in the same folder, then run:
   ```
   python FloussIT.py
   ```

The file `data.json` is created automatically when you create your first account.

## Known limitations
- Passwords are stored in plain text in `data.json` (learning project).
- The interface is in French.

## Authors
KhaleedJ and Ange Hien (1st-year GLSI students, ESGITECH 🇹🇳)
