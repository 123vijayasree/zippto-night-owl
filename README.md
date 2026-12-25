# Zippto Night Owl

Are late-night (00:00 to 04:00 IST) grocery orders making or losing money? (India AI Open, Round 2, Data Analyst)

**Answer:** losing ₹21.52 per night order, against ₹97.17 profit per day order.

## Files
- `01_clean.sql`: removes duplicates and test orders, fixes city names, converts UTC to IST, links refunds
- `02_questions.sql`: one query for each of the 12 questions
- `run.py`: runs both (`python run.py`)
- `app.py`: Streamlit dashboard (`streamlit run app.py`)

## Assumptions
- Margin follows `cost_sheet.json`: 22% of (GMV - discount) + delivery fee - rider - packaging - night store cost. Refunds are not deducted. Deducting 22% of refunded GMV gives about ₹-24 (night) and ₹95 (day).
- Refunds count against the original order's date and time.
- 56 store-nights for each of 16 night-enabled stores.

## AI use
Built with help from Claude (AI) for the SQL, dashboard and report draft.
