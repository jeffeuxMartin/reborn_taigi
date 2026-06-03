# test_gsheet.py

import gspread
from google.oauth2.service_account import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets"
]

creds = Credentials.from_service_account_file(
    "service_account.json",
    scopes=SCOPES,
)

gc = gspread.authorize(creds)

sheet = gc.open_by_key(
    "1CqJKIASylPiza2ftFki4EzwKigj0kheK_fn0nKCSog4"
)

print(sheet.worksheets())
