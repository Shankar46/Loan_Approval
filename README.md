# CrediGuard — Underwriting Desk

A credit risk assessment tool that predicts the probability of loan default using a gradient-boosted (XGBoost) model, wrapped in an interactive Streamlit dashboard.

**Live app:** _add your share.streamlit.io link here once deployed_

![CrediGuard screenshot](screenshot.png)

## What it does

Enter an applicant's financial, demographic, and location details, and the engine returns:

- A default probability score (0–100%)
- An **Approved** / **Not Eligible** verdict, based on a configurable risk cutoff
- A breakdown of supporting stats (income-to-age ratio, job tenure, residency duration)

The model was trained on historical loan approval data and uses encoded categorical features (profession, house ownership, state, city) alongside numeric applicant data.

## How it works

1. The applicant profile (income, age, experience, profession, marital status, house/vehicle ownership, location, tenure) is collected through the form.
2. Categorical fields are encoded using pre-fitted `LabelEncoder`s.
3. All features are scaled with a pre-fitted `StandardScaler`.
4. The XGBoost classifier outputs a default probability.
5. If the probability exceeds the cutoff threshold (default: 30%), the application is flagged **Not Eligible**; otherwise, **Approved**.

## Project structure

```
.
├── app.py                        # Streamlit app (UI + inference logic)
├── loan_xgb_model.pkl             # Trained XGBoost classifier
├── loan_scaler.pkl                # Fitted StandardScaler
├── loan_le_dict.pkl                # Dict of fitted LabelEncoders (Profession, House_Ownership, STATE, CITY)
├── loan_feature_order.pkl          # Exact feature order the model expects
├── loan_approval_dataset.json       # Source dataset, used to populate State → City dropdowns
└── requirements.txt                # Python dependencies
```

All five data/model files must stay in the same directory as `app.py` — the app loads them with relative paths.

## Running locally

```bash
git clone https://github.com/Shankar46/Loan_Approval.git
cd Loan_Approval
pip install -r requirements.txt
streamlit run app.py
```

The app will open at `http://localhost:8501`.

## Deployment

This app is deployed for free on [Streamlit Community Cloud](https://share.streamlit.io). Any push to the `main` branch automatically redeploys the live app.

## Tech stack

- **Streamlit** — UI and app framework
- **XGBoost** — gradient-boosted classifier for default risk
- **scikit-learn** — label encoding and feature scaling
- **pandas** — data handling

## Notes

- The risk cutoff (currently 30%) is set in `app.py` and can be adjusted to match your institution's risk appetite.
- This tool is a decision-support aid, not a substitute for full underwriting review.