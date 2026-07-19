import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import random
import time
import re
from datetime import date, timedelta, datetime


def inr(amount):
    """Format with Indian digit grouping, e.g. 3500000 -> ₹35,00,000."""
    n = int(round(amount))
    sign = "-" if n < 0 else ""
    s = str(abs(n))
    if len(s) <= 3:
        return f"₹{sign}{s}"
    last3, rest = s[-3:], s[:-3]
    rest = re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", rest)
    return f"₹{sign}{rest},{last3}"

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="RM Copilot", layout="wide", initial_sidebar_state="collapsed")

# --- BRANDING & ENTERPRISE UI CSS INJECTION ---
st.markdown("""
    <style>
        /* ---- Webfont: load Inter so typography is identical on any machine ---- */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        /* ---- Remove Streamlit chrome (the biggest "this is a prototype" tell) ---- */
        #MainMenu { visibility: hidden; }
        header { visibility: hidden; height: 0; }
        footer { visibility: hidden; height: 0; }
        [data-testid="stToolbar"] { visibility: hidden; height: 0; }
        [data-testid="stDecoration"] { display: none; }
        [data-testid="stStatusWidget"] { visibility: hidden; }

        /* ---- Global typography ---- */
        html, body, [data-testid="stAppViewContainer"], [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
        }
        h1, h2, h3, h4 {
            font-family: 'Inter', -apple-system, sans-serif !important;
            color: #FFFFFF !important;
            font-weight: 600 !important;
            letter-spacing: -0.01em;
        }

        /* Tighten the default top padding now that the header is gone */
        .block-container { padding-top: 2.5rem !important; }

        /* ---- Top branding strip ---- */
        .rmc-branding-bar {
            background-color: #FFE600;
            height: 5px;
            width: 100%;
            position: fixed;
            top: 0;
            left: 0;
            z-index: 999999;
        }

        /* ---- App header: one shared lockup so every page matches exactly ---- */
        .rmc-app-header {
            display: flex;
            align-items: center;
            font-size: 2.25rem;
            font-weight: 700;
            color: #FFFFFF;
            letter-spacing: -0.01em;
            line-height: 1.1;
            margin: 0;
        }
        .rmc-app-subtitle {
            color: #A0A0B0;
            font-size: 0.95rem;
            margin-top: 6px;
        }

        /* ---- Logo badge: square glyph mark (no letters -- the wordmark
               already says "RM Copilot", so an "RM" badge would stutter) ---- */
        .rmc-badge {
            background-color: #FFE600;
            width: 44px;
            height: 44px;
            border-radius: 8px;
            margin-right: 14px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }
        .rmc-badge svg { display: block; }

        /* ---- Primary button: yellow reserved for primary actions ---- */
        div.stButton > button[kind="primary"] {
            background-color: #FFE600 !important;
            color: #2E2E38 !important;
            border: none !important;
            font-weight: 700 !important;
            border-radius: 4px !important;
        }
        div.stButton > button[kind="primary"]:hover {
            background-color: #E5CF00 !important;
            color: #000000 !important;
            box-shadow: 0 4px 8px rgba(255, 230, 0, 0.3) !important;
        }

        /* ---- Secondary button (Back): small, fixed height so headers align ---- */
        /* NOTE: keep this height in sync with the .header-spacer on the dashboard
           so the title sits at the same vertical position on both pages. */
        div.stButton > button[kind="secondary"] {
            padding: 3px 12px !important;
            font-size: 0.82rem !important;
            font-weight: 500 !important;
            border-radius: 4px !important;
            min-height: 0 !important;
            height: 30px !important;
        }
        .header-spacer { height: 30px; }

        /* ---- Bordered cards: consistent look + consistent vertical rhythm ---- */
        div[data-testid="stVerticalBlock"] > div[style*="border"] {
            background-color: #1A1A24 !important;
            border: 1px solid #3A3A48 !important;
            border-radius: 8px !important;
            box-shadow: 0 4px 12px rgba(0,0,0,0.2) !important;
            padding: 1.25rem !important;
            margin-bottom: 1.1rem !important;
        }

        /* ---- Metric cards: wrap default st.metric in the card language ---- */
        [data-testid="stMetric"] {
            background-color: #1A1A24;
            border: 1px solid #3A3A48;
            border-radius: 8px;
            padding: 16px 18px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        }
        [data-testid="stMetricLabel"] p { color: #A0A0B0 !important; font-weight: 500 !important; }
        [data-testid="stMetricValue"] { color: #FFFFFF !important; font-weight: 700 !important; font-size: 1.9rem !important; }

        /* ---- Hero banner black text override ---- */
        .black-text-override {
            color: #000000 !important;
            font-weight: 800 !important;
            font-size: 1.4rem !important;
            margin: 0 !important;
            letter-spacing: -0.01em;
        }

        /* ---- Section titles: subtler yellow accent tick ---- */
        .rmc-section-title {
            color: #FFFFFF;
            font-size: 1.25rem;
            font-weight: 600;
            border-bottom: 1px solid #3A3A48;
            padding-bottom: 10px;
            margin-bottom: 18px;
        }
        .rmc-section-title span {
            border-bottom: 2px solid #FFE600;
            padding-bottom: 9px;
        }

        .rmc-highlight-yellow { color: #FFE600 !important; font-weight: 700; }
        .rmc-highlight-red { color: #FF4B4B !important; font-weight: 700; }

        /* Rationale point titles in white (keeps yellow as a rare accent) */
        .rmc-rationale-title { color: #FFFFFF !important; font-weight: 700; }

        .telemetry-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 0;
            border-bottom: 1px dashed #3A3A48;
        }
        .telemetry-row:last-child { border-bottom: none; }
        .telemetry-label { color: #A0A0B0; font-size: 0.95rem; font-weight: 500; }
        .telemetry-value { color: #FFFFFF; font-size: 1.05rem; font-weight: 600; text-align: right; }

        /* Expander header. NOTE: Streamlit has renamed this class across versions;
           pin your Streamlit version so this keeps applying. Newer builds also
           expose [data-testid="stExpander"], targeted here as a fallback. */
        .streamlit-expanderHeader,
        [data-testid="stExpander"] summary {
            font-weight: 600 !important;
            color: #E0E0E0 !important;
            background-color: #2E2E38 !important;
            border-radius: 4px !important;
        }
    </style>
    <div class="rmc-branding-bar"></div>
""", unsafe_allow_html=True)

# --- BADGE MARK ---
# Inline SVG (not an icon font or unicode glyph) so the mark renders identically
# on every machine regardless of installed fonts. Defined once, used on both pages.
BADGE = (
    '<span class="rmc-badge">'
    '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" '
    'stroke="#2E2E38" stroke-width="2" stroke-linecap="round">'
    '<circle cx="12" cy="12" r="9"/>'
    '<circle cx="12" cy="12" r="4"/>'
    '<line x1="12" y1="12" x2="19" y2="7"/>'
    '</svg></span>'
)

# --- SESSION STATE MANAGEMENT ---
if "current_page" not in st.session_state:
    st.session_state.current_page = "CRM_Dashboard"
if "selected_customer" not in st.session_state:
    st.session_state.selected_customer = None
if "portfolio_scanned" not in st.session_state:
    st.session_state.portfolio_scanned = False

def navigate_to_copilot(customer_id):
    st.session_state.selected_customer = customer_id
    st.session_state.current_page = "Copilot_View"

def navigate_to_crm():
    st.session_state.selected_customer = None
    st.session_state.current_page = "CRM_Dashboard"

# --- MOCK DATA GENERATOR ---
@st.cache_data
def generate_customer_database(n_accounts=250):
    # Fixed seed so the random placement is the same every run -- reproducible
    # for a live demo (you always know which account IDs are the opportunities).
    random.seed(42)

    # ---- Timeline anchored to TODAY so dates/countdowns never go stale ----
    today = date.today()

    def _month_label(months_ago):
        y, m = today.year, today.month - months_ago
        while m <= 0:
            m += 12
            y -= 1
        return date(y, m, 1).strftime("%b %Y")

    m5, m4, m3, m2, m1 = (_month_label(5), _month_label(4), _month_label(3), _month_label(2), _month_label(1))
    this_mo = today.strftime("%b %Y")

    # FD maturities are N days from today, so the countdown genuinely ticks down.
    fd1_days, fd2_days = 21, 12
    fd1_date = (today + timedelta(days=fd1_days)).strftime("%d %b %Y")
    fd2_date = (today + timedelta(days=fd2_days)).strftime("%d %b %Y")

    surnames = [
        "Sharma", "Verma", "Iyer", "Patel", "Singh", "Rao", "Gupta", "Deshmukh", "Nair", "Reddy",
        "Mehta", "Kapoor", "Joshi", "Malhotra", "Chopra", "Bose", "Banerjee", "Pillai", "Menon",
        "Saxena", "Agarwal", "Bhat", "Kulkarni", "Shetty", "Desai"
    ]
    first_names = [
        "Aarav", "Vivaan", "Aditya", "Arjun", "Reyansh", "Kabir", "Ananya", "Diya", "Aisha", "Saanvi",
        "Ishaan", "Rohan", "Karan", "Neha", "Priya", "Riya", "Sneha", "Pooja", "Vikram", "Rahul",
        "Anjali", "Kavya", "Meera", "Nikhil", "Sanjay", "Deepak", "Manish", "Ritu", "Sunita", "Anil",
        "Suresh", "Kiran", "Divya", "Tara", "Varun", "Aditi", "Harsh", "Naveen", "Gaurav", "Lakshmi"
    ]

    # ---- The six high-value profiles: two per use case ----
    # Identity fields (CustomerID / Name) are added when they're placed below.
    special_profiles = [
        # ===== USE CASE 1: INCREASE CARD LIMIT (customer A) =====
        {
            "Segment": "Salaried", "Income_LPA": 24, "Monthly_Spend": 180000, "Credit_Score": 765,
            "DTI_Ratio": 22, "Credit_Utilization": 92, "Tenure": 4, "Inquiries": 0,
            "Travel_Spend": 50000, "Retail_Spend": 80000, "Dining_Spend": 50000,
            "Pattern": "Card Limit Often Full",
            "Recommendation": "Increase Card Limit",
            "Age": 31, "PreApproved": "Card limit up to ₹5,00,000", "LastContact": "No contact in 90 days", "PrimaryBank": "Primary bank (salary)", "ContactConsent": "Calls & Email OK",
            "Products": [
                "Savings Account — ₹1.2L avg balance",
                "Salary Account — active",
                "Credit Card — Platinum · Limit ₹2,00,000 (92% used)",
                "No fixed deposit or investments yet"
            ],
            "Alert": "This customer's card hits its full limit by the 20th of every month, then they pay it down by hand to keep spending. They always pay in full, so this is heavy use, not money trouble.",
            "Evidence": [
                f"{m4}: Card hit its limit mid-month. Customer paid ₹65,000 a day later to free it up.",
                f"{m3}: Card hit its limit again. Customer paid ₹70,000 the same day.",
                f"{m2}: Card hit its limit. Customer paid ₹60,000 the next day.",
                f"{m1}: Card hit its limit. Customer paid ₹75,000 to free it up."
            ],
            "Rationale": [
                "**Low Risk:** They always pay on time and in full, so a bigger limit is safe.",
                "**They Want to Spend More:** They keep hitting the limit, so the card is holding them back, not their money. A limit about 2.5x higher fits how much they actually spend.",
                "**Keep Their Business:** If we don't raise the limit, the extra spending will likely move to another bank's card."
            ]
        },
        # ===== USE CASE 1: INCREASE CARD LIMIT (customer B) =====
        {
            "Segment": "Self-Employed", "Income_LPA": 36, "Monthly_Spend": 260000, "Credit_Score": 780,
            "DTI_Ratio": 18, "Credit_Utilization": 95, "Tenure": 6, "Inquiries": 1,
            "Travel_Spend": 90000, "Retail_Spend": 100000, "Dining_Spend": 70000,
            "Pattern": "Card Limit Often Full",
            "Recommendation": "Increase Card Limit",
            "Age": 39, "PreApproved": "Card limit up to ₹8,00,000", "LastContact": f"{m3} · annual review", "PrimaryBank": "Primary bank", "ContactConsent": "Calls & Email OK",
            "Products": [
                "Savings Account — ₹2.0L avg balance",
                "Current Account — business",
                "Credit Card — Signature · Limit ₹2,75,000 (95% used)",
                "No fixed deposit or investments yet"
            ],
            "Alert": "This customer maxes out their card more than once a month and clears it by hand each time, even though they have plenty of cash. The limit is simply too small for how much they spend.",
            "Evidence": [
                f"{m4}: Paid ₹1,20,000 across the month to keep clearing the card.",
                f"{m3}: Card maxed out twice. Paid ₹1,50,000 to free it up.",
                f"{m2}: Card use reached 95%. Paid ₹1,10,000.",
                f"{m1}: Card maxed out again. Paid ₹1,40,000."
            ],
            "Rationale": [
                "**Low Risk:** Always paid in full and on time, so a bigger limit is safe.",
                "**High Spender:** ₹2.6L a month runs through this card. A limit about 3x higher matches their real spending.",
                "**Keep Their Business:** A spender this active is a top target for other banks' premium cards."
            ]
        },
        # ===== USE CASE 2: OFFER WEALTH MANAGEMENT (customer A) =====
        {
            "Segment": "Salaried HNI", "Income_LPA": 42, "Monthly_Spend": 65000, "Credit_Score": 795,
            "DTI_Ratio": 12, "Credit_Utilization": 15, "Tenure": 5, "Inquiries": 0,
            "Travel_Spend": 20000, "Retail_Spend": 25000, "Dining_Spend": 20000,
            "Pattern": "Investing Outside the Bank",
            "Recommendation": "Offer Wealth Management",
            "Age": 37, "PreApproved": "Wealth advisory · Priority tier", "LastContact": "No contact in 90 days", "PrimaryBank": "Primary bank (salary)", "ContactConsent": "Calls & Email OK",
            "Products": [
                "Salary Account — active",
                "Savings Account — ₹3.5L avg balance",
                "Credit Card — Platinum · Limit ₹4,00,000 (15% used)",
                "No investment or demat account with us"
            ],
            "Alert": "About 40% of this customer's salary moves to an outside investment account within two days of payday, every month. They invest actively, just not with us.",
            "Evidence": [
                f"{m4}: Salary credited early in the month. ₹1,20,000 sent to an outside investing account two days later.",
                f"{m3}: Same pattern — ₹1,20,000 sent out within two days of payday.",
                f"{m2}: ₹1,20,000 sent out again, two days after salary.",
                f"{m1}: ₹1,20,000 sent out, same pattern."
            ],
            "Rationale": [
                "**We're Losing the Money:** They clearly want to invest, but the funds go to another company.",
                "**One Place for Everything:** We can offer to handle their investing and banking together in one app.",
                "**Match the Competition:** Offer low-cost direct funds or a personal advisor so there's no reason to go elsewhere."
            ]
        },
        # ===== USE CASE 2: OFFER WEALTH MANAGEMENT (customer B) =====
        {
            "Segment": "Salaried HNI", "Income_LPA": 55, "Monthly_Spend": 90000, "Credit_Score": 800,
            "DTI_Ratio": 10, "Credit_Utilization": 18, "Tenure": 8, "Inquiries": 0,
            "Travel_Spend": 35000, "Retail_Spend": 35000, "Dining_Spend": 20000,
            "Pattern": "Investing Outside the Bank",
            "Recommendation": "Offer Wealth Management",
            "Age": 45, "PreApproved": "Zero-commission direct funds", "LastContact": f"{m4} · declined FD", "PrimaryBank": "Primary bank", "ContactConsent": "Calls & Email OK",
            "Products": [
                "Savings Account — ₹6–8L (often idle)",
                "Credit Card — Signature · Limit ₹6,00,000 (18% used)",
                "No investment or demat account with us"
            ],
            "Alert": "This customer keeps a high balance with us but sends large amounts to an outside investing app every few weeks. The savings sit idle here, then leave to be invested elsewhere.",
            "Evidence": [
                f"{m3}: ₹3,00,000 sent to an outside investing app.",
                f"{m2}: ₹2,50,000 sent to the same app.",
                f"{m1}: ₹3,50,000 sent to the same app.",
                "Balance: Keeps ₹6–8L in savings earning little before moving it out to invest."
            ],
            "Rationale": [
                "**Idle Money Leaving:** Cash sits in savings, then goes out to be invested by another company.",
                "**We Can Do Both:** Offer to invest that money for them and keep it within the bank.",
                "**Personal Touch:** A dedicated advisor and easy in-app investing give them a reason to stay."
            ]
        },
        # ===== USE CASE 3: OFFER BETTER FD RENEWAL (customer A) =====
        {
            "Segment": "Affluent", "Income_LPA": 30, "Monthly_Spend": 70000, "Credit_Score": 788,
            "DTI_Ratio": 9, "Credit_Utilization": 14, "Tenure": 7, "Inquiries": 0,
            "Travel_Spend": 25000, "Retail_Spend": 30000, "Dining_Spend": 15000,
            "Deposit_Balance": 1800000, "Maturity_Date": fd1_date, "Days_To_Maturity": fd1_days, "Value_At_Risk": 1800000,
            "Pattern": "Deposit May Move Out",
            "Recommendation": "Offer Better FD Renewal",
            "Age": 49, "PreApproved": "Renewal rate +0.40% preferential", "LastContact": "No contact in 90 days", "PrimaryBank": "Primary bank", "ContactConsent": "Calls & Email OK",
            "Products": [
                "Savings Account — ₹4.0L avg balance",
                f"Fixed Deposit — ₹18,00,000 · matures {fd1_date} · auto-renew OFF",
                "Credit Card — Gold · Limit ₹1,50,000 (14% used)"
            ],
            "Alert": f"A ₹18,00,000 deposit matures in {fd1_days} days ({fd1_date}) and is not set to renew. The customer has been checking our renewal rates and recently added another bank's account — signs the money may leave.",
            "Evidence": [
                "Most deposits maturing this month renew on their own. This one is flagged because it is large and shows signs of leaving.",
                f"{m2}: Looked at our FD renewal rates twice online, but did not renew.",
                f"{m1}: Sent a small test transfer (₹25,000) to a new account at another bank.",
                f"{this_mo}: No renewal set; auto-renew is turned off.",
                f"Matures: ₹18,00,000 on {fd1_date} — {fd1_days} days left."
            ],
            "Rationale": [
                "**Worth Saving:** Maturity is when money most often leaves. ₹18L is at stake here.",
                f"**Act Now:** {fd1_days} days is enough time to call, get a better rate approved, and renew before it leaves. After maturity it's too late.",
                "**Help, Don't Sell:** Offer a better renewal rate and an auto-sweep so spare cash keeps earning — a service they'll value."
            ]
        },
        # ===== USE CASE 3: OFFER BETTER FD RENEWAL (customer B) =====
        {
            "Segment": "Affluent HNI", "Income_LPA": 60, "Monthly_Spend": 120000, "Credit_Score": 805,
            "DTI_Ratio": 8, "Credit_Utilization": 10, "Tenure": 9, "Inquiries": 0,
            "Travel_Spend": 45000, "Retail_Spend": 45000, "Dining_Spend": 30000,
            "Deposit_Balance": 3500000, "Maturity_Date": fd2_date, "Days_To_Maturity": fd2_days, "Value_At_Risk": 3500000,
            "Pattern": "Deposit May Move Out",
            "Recommendation": "Offer Better FD Renewal",
            "Age": 56, "PreApproved": "Renewal rate +0.50% preferential", "LastContact": f"{m5} · routine review", "PrimaryBank": "Primary bank", "ContactConsent": "Calls & Email OK",
            "Products": [
                "Savings Account — ₹7.0L avg balance",
                f"Fixed Deposit — ₹35,00,000 · matures {fd2_date} · auto-renew OFF",
                "Credit Card — Signature · Limit ₹3,00,000 (10% used)"
            ],
            "Alert": f"A ₹35,00,000 deposit matures in just {fd2_days} days ({fd2_date}). The customer recently moved a large sum to another bank and has not set this deposit to renew — a strong sign it may follow.",
            "Evidence": [
                f"{m2}: Looked at our FD renewal rates; no renewal set.",
                f"{m1}: Moved ₹5,00,000 to an account at another bank.",
                f"{this_mo}: Auto-renew is off; no instructions on file.",
                f"Matures: ₹35,00,000 on {fd2_date} — only {fd2_days} days left."
            ],
            "Rationale": [
                "**Big Money at Risk:** ₹35L is days from maturing with no plan to keep it here.",
                f"**Very Little Time:** Only {fd2_days} days left — this needs a call today to renew in time.",
                "**Help, Don't Sell:** A better renewal rate plus an auto-sweep keeps the money working and shows we're looking out for them."
            ]
        },
    ]

    # Build every first+surname combination, shuffle, and take the first
    # n_accounts -- guarantees a unique name for every account.
    all_names = [f"{fn} {sn}" for fn in first_names for sn in surnames]
    random.shuffle(all_names)
    assert len(all_names) >= n_accounts, "Not enough unique name combinations for the book size"
    names_pool = all_names[:n_accounts]

    # Drop the six profiles at random (but reproducible) positions in the book.
    special_positions = random.sample(range(n_accounts), len(special_profiles))
    pos_to_profile = dict(zip(special_positions, special_profiles))

    data = []
    for idx in range(n_accounts):
        cust_id = f"C-{10001 + idx}"
        name = names_pool[idx]

        # Contact details derived deterministically (synthetic; shown with a tag)
        email = f"{name.lower().replace(' ', '.')}@email.com"
        mobile = f"+91 {70000 + (idx * 53) % 29999:05d} {(idx * 31769) % 100000:05d}"
        best_time = ["Weekday evenings", "Weekday mornings", "Weekends", "Afternoons (1–4 PM)"][idx % 4]

        if idx in pos_to_profile:
            row = {"CustomerID": cust_id, "Name": name}
            row.update(pos_to_profile[idx])
            # Notional total balance held with the bank (drives portfolio AUM).
            # FD-renewal customers anchor on their deposit; others get an
            # affluent-range balance.
            if row.get("Value_At_Risk", 0):
                row["Balance"] = row["Deposit_Balance"] + random.randint(300000, 700000)
            else:
                row["Balance"] = random.randint(800000, 3500000)
        else:
            # Background customer -- nothing to act on
            row = {
                "CustomerID": cust_id, "Name": name, "Segment": "Retail",
                "Income_LPA": random.randint(6, 15), "Monthly_Spend": random.randint(25000, 80000),
                "Credit_Score": random.randint(650, 800), "DTI_Ratio": random.randint(10, 50),
                "Credit_Utilization": random.randint(10, 70), "Tenure": random.randint(1, 10),
                "Inquiries": random.randint(0, 3),
                "Travel_Spend": 10000, "Retail_Spend": 15000, "Dining_Spend": 5000,
                "Balance": random.randint(150000, 3000000),
                "Age": random.randint(25, 65),
                "PreApproved": "None active",
                "LastContact": random.choice(["No contact in 90 days", "Contacted last month", "Contacted last quarter"]),
                "PrimaryBank": random.choice(["Primary bank", "Secondary bank"]),
                "ContactConsent": random.choice(["Calls & Email OK", "Email only", "Do Not Disturb"]),
                "Products": ["Savings Account — active", "Credit Card — Classic · Limit ₹1,00,000"],
                "Pattern": "Stable",
                "Recommendation": "No Action Needed",
                "Alert": "Money in and out is balanced. Nothing unusual to act on right now.",
                "Evidence": ["No unusual activity in the last 90 days."],
                "Rationale": [
                    "**Leave Them Be:** No need to pitch anything now — that can annoy a happy customer.",
                    "**Keep Watching:** We'll flag them if something changes, like a big life event or money moving out."
                ]
            }

        row["Email"] = email
        row["Mobile"] = mobile
        row["BestTime"] = best_time
        data.append(row)

    return pd.DataFrame(data)

df = generate_customer_database()

# The deposit fields only exist on the FD-renewal profiles; give every other row
# a clean default so the DataFrame is uniform and downstream guards stay simple.
_retention_defaults = {"Value_At_Risk": 0, "Deposit_Balance": 0, "Days_To_Maturity": 0, "Maturity_Date": "—"}
for _col, _default in _retention_defaults.items():
    if _col not in df.columns:
        df[_col] = _default
    df[_col] = df[_col].fillna(_default)

# ==========================================
# PAGE 1: CRM DASHBOARD
# ==========================================
if st.session_state.current_page == "CRM_Dashboard":

    # Reserve the same vertical space the Back button occupies on the deep-dive
    # page, so the heading sits at the identical position on both pages.
    st.markdown("<div class='header-spacer'></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='rmc-app-header'>{BADGE}RM Copilot</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='rmc-app-subtitle'>Relationship Management Console | Region: APAC | Active Accounts: {df.shape[0]}</div>", unsafe_allow_html=True)
    st.divider()

    m1, m2, m3, m4, m5 = st.columns(5)
    total_accounts = df.shape[0]
    aum_display = f"₹ {df['Balance'].sum() / 1e7:.1f} Cr"  # derived from account balances

    if st.session_state.portfolio_scanned:
        total_at_risk = df["Value_At_Risk"].sum()
        active_opportunities = df[df["Recommendation"] != "No Action Needed"].shape[0]
        m1.metric("Total Accounts", f"{total_accounts}", "APAC book", delta_color="off")
        m2.metric("Total Portfolio AUM", aum_display, "+1.2%")
        m3.metric("Opportunities Found", f"{active_opportunities}", "Scan complete", delta_color="off")
        m4.metric("Balances at Risk", f"₹ {total_at_risk/100000:.1f} L", "Needs a call", delta_color="inverse")
        m5.metric("System Status", "Copilot Online", "[Active]", delta_color="off")
    else:
        m1.metric("Total Accounts", f"{total_accounts}", "APAC book", delta_color="off")
        m2.metric("Total Portfolio AUM", aum_display, "+1.2%")
        m3.metric("Opportunities Found", "--", "Awaiting scan", delta_color="off")
        m4.metric("Balances at Risk", "--", "Awaiting scan", delta_color="off")
        m5.metric("System Status", "Copilot Standby", "[Idle]", delta_color="off")

    st.markdown("### Client Database")

    if not st.session_state.portfolio_scanned:
        st.caption("Standard customer list. Run the scan to find customers worth a call.")
    else:
        st.caption("Scan complete. Pick a customer to see why they were flagged and what to do.")

    action_col1, action_col2 = st.columns([3, 1], gap="medium")

    with action_col1:
        if not st.session_state.portfolio_scanned:
            display_df = df[["CustomerID", "Name", "Segment", "Income_LPA", "Monthly_Spend", "Credit_Score"]].copy()
        else:
            show_flagged = st.checkbox("Show flagged customers only", value=True)
            working_df = df[df["Recommendation"] != "No Action Needed"] if show_flagged else df
            display_df = working_df[["CustomerID", "Name", "Income_LPA", "Monthly_Spend", "Credit_Score", "Recommendation", "Pattern"]].copy()
            display_df = display_df.rename(columns={"Pattern": "Key Signal", "Recommendation": "Recommended Action"})

        display_df["Monthly_Spend"] = display_df["Monthly_Spend"].apply(lambda x: f"₹ {x:,}")
        display_df["Income_LPA"] = display_df["Income_LPA"].apply(lambda x: f"{x} LPA")
        display_df["Credit_Score"] = display_df["Credit_Score"].astype(str)

        selection_event = st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            height=400,
            on_select="rerun",
            selection_mode="single-row"
        )

        clicked_cust_id = None
        if selection_event.selection.rows:
            selected_row_index = selection_event.selection.rows[0]
            clicked_cust_id = display_df.iloc[selected_row_index]["CustomerID"]

    with action_col2:
        st.markdown("#### Action Center")

        if not st.session_state.portfolio_scanned:
            st.info("Execute a portfolio-wide scan to flag high-propensity targets.")
            if st.button("Scan Portfolio", type="primary", use_container_width=True):
                with st.spinner(f"Analyzing {df.shape[0]} accounts..."):
                    time.sleep(1.5)
                    st.session_state.portfolio_scanned = True
                    st.rerun()
        else:
            st.success("Scan Complete.")
            st.info("Pick a customer to see the full reasoning.")

            all_ids = df["CustomerID"].tolist()
            default_index = 0

            if clicked_cust_id and clicked_cust_id in all_ids:
                default_index = all_ids.index(clicked_cust_id)

            selected_id = st.selectbox("Select Client ID:", all_ids, index=default_index)

            if st.button("View Deep Dive", type="primary", use_container_width=True):
                navigate_to_copilot(selected_id)
                st.rerun()

    # Faint disclosure footer (kept out of the header so it doesn't distract)
    st.markdown(
        "<div style='margin-top:48px; padding-top:14px; border-top:1px solid #23232E; "
        "text-align:center; color:#4A4A58; font-size:0.72rem;'>"
        "Illustrative, synthetic data — not real customer records.</div>",
        unsafe_allow_html=True
    )

# ==========================================
# PAGE 2: CLIENT DETAIL (ENTERPRISE UI)
# ==========================================
elif st.session_state.current_page == "Copilot_View":

    # GUARD: bounce back to CRM if no valid customer is selected
    # (prevents an .iloc[0] crash on an empty DataFrame from a desynced state).
    match = df[df["CustomerID"] == st.session_state.selected_customer]
    if st.session_state.selected_customer is None or match.empty:
        st.warning("No customer selected. Returning to the CRM dashboard...")
        navigate_to_crm()
        st.rerun()

    customer = match.iloc[0]

    back_col, _ = st.columns([2, 9])
    with back_col:
        if st.button("← Back to CRM", type="secondary"):
            navigate_to_crm()
            st.rerun()
    st.markdown(f"<div class='rmc-app-header'>{BADGE}Client Detail: {customer['Name']}</div>", unsafe_allow_html=True)

    st.divider()

    with st.spinner("RM Copilot rendering intelligence..."):
        time.sleep(0.5)

    col_data, col_intel = st.columns([1, 2.2], gap="large")

    with col_data:
        # ---- Contact card ----
        with st.container(border=True):
            st.markdown('<div class="rmc-section-title"><span>Contact</span></div>', unsafe_allow_html=True)
            contact_html = f'<div class="telemetry-row"><span class="telemetry-label">Email</span><span class="telemetry-value" style="font-weight:500; font-size:0.92rem; word-break:break-all;">{customer["Email"]}</span></div>'
            contact_html += f'<div class="telemetry-row"><span class="telemetry-label">Mobile</span><span class="telemetry-value" style="font-weight:500;">{customer["Mobile"]}</span></div>'
            contact_html += f'<div class="telemetry-row"><span class="telemetry-label">Best time</span><span class="telemetry-value" style="font-weight:500;">{customer["BestTime"]}</span></div>'
            st.markdown(contact_html, unsafe_allow_html=True)
            st.markdown("<div style='color:#6A6A78; font-size:0.75rem; margin-top:10px;'>Illustrative, synthetic data</div>", unsafe_allow_html=True)

        # ---- Customer snapshot ----
        with st.container(border=True):
            st.markdown('<div class="rmc-section-title"><span>Customer Snapshot</span></div>', unsafe_allow_html=True)
            util = customer['Credit_Utilization']
            util_band = "High" if util > 80 else "Moderate" if util > 40 else "Low"
            util_color_class = "rmc-highlight-red" if util > 80 else ""

            age = int(customer["Age"])
            life_stage = ("Early Career" if age < 30 else "Establishing" if age < 40
                          else "Wealth Building" if age < 50 else "Pre-Retirement" if age < 60 else "Retirement")
            pa = customer["PreApproved"]
            pa_color = "#FFE600" if pa != "None active" else "#A0A0B0"
            consent = customer["ContactConsent"]
            consent_color = "#FF6B6B" if consent == "Do Not Disturb" else ("#C9A24B" if consent == "Email only" else "#5BBF7B")

            # Identity + call-readiness first (what an RM scans before dialling)
            telemetry_html = f'<div class="telemetry-row"><span class="telemetry-label">Segment</span><span class="telemetry-value">{customer["Segment"]}</span></div>'
            telemetry_html += f'<div class="telemetry-row"><span class="telemetry-label">Age</span><span class="telemetry-value">{age} · {life_stage}</span></div>'
            telemetry_html += f'<div class="telemetry-row"><span class="telemetry-label">Relationship</span><span class="telemetry-value">{customer["PrimaryBank"]}</span></div>'
            telemetry_html += f'<div class="telemetry-row"><span class="telemetry-label">Relationship Value</span><span class="telemetry-value">₹{customer["Balance"]/100000:.1f}L</span></div>'
            telemetry_html += f'<div class="telemetry-row"><span class="telemetry-label">Pre-approved</span><span class="telemetry-value" style="color:{pa_color};">{pa}</span></div>'
            telemetry_html += f'<div class="telemetry-row"><span class="telemetry-label">Contact consent</span><span class="telemetry-value" style="color:{consent_color};">{consent}</span></div>'
            telemetry_html += f'<div class="telemetry-row"><span class="telemetry-label">Last contact</span><span class="telemetry-value">{customer["LastContact"]}</span></div>'
            telemetry_html += f'<div class="telemetry-row"><span class="telemetry-label">Bureau Score</span><span class="telemetry-value">{customer["Credit_Score"]} (Good)</span></div>'
            telemetry_html += f'<div class="telemetry-row"><span class="telemetry-label">Credit Util</span><span class="telemetry-value {util_color_class}">{util}% ({util_band})</span></div>'
            telemetry_html += '<div class="telemetry-row"><span class="telemetry-label">Repayment</span><span class="telemetry-value">100% Full</span></div>'
            telemetry_html += f'<div class="telemetry-row"><span class="telemetry-label">Income (LPA)</span><span class="telemetry-value">₹{customer["Income_LPA"]}</span></div>'
            telemetry_html += f'<div class="telemetry-row"><span class="telemetry-label">DTI Ratio</span><span class="telemetry-value">{customer["DTI_Ratio"]}%</span></div>'
            telemetry_html += f'<div class="telemetry-row"><span class="telemetry-label">Tenure</span><span class="telemetry-value">{customer["Tenure"]} Yrs</span></div>'

            # Deposit rows surface only for the retention / flight-risk profile
            if customer["Value_At_Risk"] > 0:
                telemetry_html += f'<div class="telemetry-row"><span class="telemetry-label">FD Balance</span><span class="telemetry-value">{inr(customer["Deposit_Balance"])}</span></div>'
                telemetry_html += f'<div class="telemetry-row"><span class="telemetry-label">FD Maturity</span><span class="telemetry-value rmc-highlight-red">{int(customer["Days_To_Maturity"])}d ({customer["Maturity_Date"]})</span></div>'

            st.markdown(telemetry_html, unsafe_allow_html=True)

        # ---- Products held with the bank ----
        with st.container(border=True):
            st.markdown('<div class="rmc-section-title"><span>Products with the Bank</span></div>', unsafe_allow_html=True)
            products_html = ""
            for p in customer["Products"]:
                # Highlight gaps ("No ...") in muted amber so the whitespace stands out
                is_gap = p.strip().lower().startswith("no ")
                color = "#C9A24B" if is_gap else "#E0E0E0"
                products_html += f'<div style="padding:9px 0; border-bottom:1px dashed #3A3A48; color:{color}; font-size:0.95rem; line-height:1.4;">{p}</div>'
            st.markdown(products_html, unsafe_allow_html=True)

        # ---- Spending ----
        with st.container(border=True):
            st.markdown('<div class="rmc-section-title"><span>Spending</span></div>', unsafe_allow_html=True)
            # Last completed month relative to today (e.g. "May 2026" if run in June).
            _spend_period = (date.today().replace(day=1) - timedelta(days=1)).strftime("%B %Y")
            st.markdown(f"<div style='color:#A0A0B0; font-size:0.82rem; margin-top:-8px; margin-bottom:10px;'>{_spend_period}</div>", unsafe_allow_html=True)
            # Order fixed so Retail=yellow, Travel=blue, Dining=grey.
            spend_data = pd.DataFrame({
                "Category": ["Retail", "Travel", "Dining"],
                "Amount": [customer["Retail_Spend"], customer["Travel_Spend"], customer["Dining_Spend"]]
            })
            chart_colors = ["#FFE600", "#8FA6C9", "#D8D8E0"]

            def _fmt_amt(a):
                if a >= 100000:
                    return f"₹{a / 100000:.1f}L"
                if a >= 1000:
                    return f"₹{a / 1000:.0f}K"
                return f"₹{a:.0f}"

            slice_labels = [f"{c}<br>{_fmt_amt(a)}" for c, a in zip(spend_data["Category"], spend_data["Amount"])]

            # Two overlaid pies: base = coloured slices + outside name/amount labels;
            # overlay = transparent fill that only carries the inside % labels.
            fig = go.Figure()
            fig.add_trace(go.Pie(
                labels=spend_data["Category"], values=spend_data["Amount"],
                hole=0.5, sort=False, direction="clockwise",
                marker=dict(colors=chart_colors, line=dict(color="#1A1A24", width=2)),
                text=slice_labels, textinfo="text", textposition="outside",
                textfont=dict(size=12, color="#E5E5EC", family="Inter"),
                hoverinfo="label+value", showlegend=False
            ))
            fig.add_trace(go.Pie(
                labels=spend_data["Category"], values=spend_data["Amount"],
                hole=0.5, sort=False, direction="clockwise",
                marker=dict(colors=["rgba(0,0,0,0)"] * len(spend_data), line=dict(width=0)),
                textinfo="percent", textposition="inside", insidetextorientation="horizontal",
                textfont=dict(size=13, color="#1A1A24", family="Inter"),
                hoverinfo="skip", showlegend=False
            ))
            fig.update_layout(
                margin=dict(t=30, b=30, l=70, r=70),
                height=270,
                showlegend=False,
                uniformtext_minsize=10, uniformtext_mode="show",
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
            )
            st.plotly_chart(fig, use_container_width=True)

    with col_intel:
        st.markdown('<div class="rmc-section-title"><span>Reasoning Engine</span></div>', unsafe_allow_html=True)

        # Lightweight action log (session-only). Shows the last logged action so a
        # returning RM sees what was already done.
        log_key = f"actionlog_{customer['CustomerID']}"
        if log_key not in st.session_state:
            st.session_state[log_key] = []
        if st.session_state[log_key]:
            _last = st.session_state[log_key][-1]
            _note = f" · &ldquo;{_last['note']}&rdquo;" if _last["note"] else ""
            st.markdown(
                f"<div style='color:#8A8A98; font-size:0.85rem; margin-bottom:14px;'>"
                f"Last action: <span style='color:#C8C8D0;'>{_last['outcome']}</span> · {_last['date']}{_note}</div>",
                unsafe_allow_html=True
            )

        # 0. RETENTION VALUE-AT-RISK SURFACE (flight-risk profiles only)
        if customer["Value_At_Risk"] > 0:
            days = int(customer["Days_To_Maturity"])
            var_html = (
                '<div style="display: flex; gap: 14px; margin-bottom: 16px;">'
                '<div style="flex: 1; background-color: #2A2410; border: 1px solid #5A4A14; border-radius: 8px; padding: 16px 18px;">'
                '<div style="color: #A0A0B0; font-size: 0.85rem; margin-bottom: 6px;">Balances at Risk</div>'
                f'<div style="color: #FFE600; font-size: 1.7rem; font-weight: 800; letter-spacing: -0.01em;">{inr(customer["Value_At_Risk"])}</div>'
                '<div style="color: #A0A0B0; font-size: 0.8rem; margin-top: 2px;">Fixed deposit corpus</div>'
                '</div>'
                '<div style="flex: 1; background-color: #231B1B; border: 1px solid #5A2A2A; border-radius: 8px; padding: 16px 18px;">'
                '<div style="color: #A0A0B0; font-size: 0.85rem; margin-bottom: 6px;">Maturity Countdown</div>'
                f'<div style="color: #FF4B4B; font-size: 1.7rem; font-weight: 800;">{days} days</div>'
                f'<div style="color: #A0A0B0; font-size: 0.8rem; margin-top: 2px;">Matures {customer["Maturity_Date"]}</div>'
                '</div>'
                '</div>'
            )
            st.markdown(var_html, unsafe_allow_html=True)

        # 1. BEHAVIORAL ANOMALY
        alert_html = f'<div style="background-color: #231B1B; border-left: 4px solid #FF4B4B; padding: 18px 22px; border-radius: 0 6px 6px 0; margin-bottom: 12px; border-top: 1px solid #3A2A2A; border-right: 1px solid #3A2A2A; border-bottom: 1px solid #3A2A2A;"><strong style="color: #FF4B4B; font-size: 1.15rem; display: block; margin-bottom: 8px;">What We Noticed</strong><span style="color: #E0E0E0; line-height: 1.5; font-size: 1.05rem;">{customer["Alert"]}</span></div>'
        st.markdown(alert_html, unsafe_allow_html=True)

        with st.expander("View Transaction Evidence (Verified by Telemetry)"):
            for line in customer['Evidence']:
                st.markdown(f"- {line}")

        st.markdown("<div style='margin-top: 1.1rem;'></div>", unsafe_allow_html=True)

        # 2. OPTIMAL ACTION
        if customer['Recommendation'] != "No Action Needed":
            hero_html = (
                '<div style="background-color: #1A1A24; border: 1px solid #3A3A48; border-left: 5px solid #FFE600; '
                'border-radius: 6px; padding: 18px 22px; margin-bottom: 24px;">'
                '<div style="color: #FFE600; font-size: 0.72rem; font-weight: 700; letter-spacing: 0.14em; margin-bottom: 6px;">RECOMMENDED ACTION</div>'
                f'<div style="color: #FFE600; font-size: 1.45rem; font-weight: 800; letter-spacing: -0.01em;">{customer["Recommendation"]}</div>'
                '</div>'
            )
        else:
            hero_html = (
                '<div style="background-color: #1A1A24; border: 1px solid #3A3A48; border-left: 5px solid #5A5A68; '
                'border-radius: 6px; padding: 18px 22px; margin-bottom: 24px;">'
                '<div style="color: #A0A0B0; font-size: 0.72rem; font-weight: 700; letter-spacing: 0.14em; margin-bottom: 6px;">STATUS</div>'
                f'<div style="color: #FFFFFF; font-size: 1.3rem; font-weight: 700;">{customer["Recommendation"]}</div>'
                '</div>'
            )
        st.markdown(hero_html, unsafe_allow_html=True)

        # 3. STRATEGIC RATIONALE
        rationale_html = '<div style="background-color: #1A1A24; border: 1px solid #3A3A48; padding: 22px; border-radius: 6px; margin-bottom: 30px;"><h4 style="color: #FFFFFF; margin-top: 0; margin-bottom: 16px; border-bottom: 1px solid #3A3A48; padding-bottom: 12px;">Why This Matters</h4>'

        for line in customer['Rationale']:
            if "**" in line:
                parts = line.split("**")
                if len(parts) >= 3:
                    title = parts[1]
                    desc = parts[2]
                    rationale_html += f'<div style="margin-bottom: 16px; padding-left: 12px; border-left: 3px solid #FFE600;"><span class="rmc-rationale-title">{title}</span><br><span style="color: #D0D0D0; font-size: 1rem; line-height: 1.4; display: inline-block; margin-top: 4px;">{desc.strip(" :")}</span></div>'

        rationale_html += '</div>'
        st.markdown(rationale_html, unsafe_allow_html=True)

        # Action logger -- collapsed by default. Two tabs inside one box:
        # "Log" (the form) and "Recent" (the history, most recent first).
        _log = st.session_state[log_key]
        _exp_label = f"Action log · {len(_log)} logged" if _log else "Action log"
        with st.expander(_exp_label):
            tab_log, tab_recent = st.tabs(["Log", "Recent"])

            with tab_log:
                _outcome = st.selectbox(
                    "Outcome",
                    ["Interested", "Call back later", "Not reached", "Declined"],
                    key=f"oc_{customer['CustomerID']}"
                )
                _note = st.text_input(
                    "Note (optional)",
                    key=f"nt_{customer['CustomerID']}",
                    placeholder="e.g. wants to compare rates first"
                )
                if st.button("Log", key=f"logbtn_{customer['CustomerID']}"):
                    st.session_state[log_key].append({
                        "outcome": _outcome, "note": _note, "date": datetime.now().strftime("%d %b, %H:%M")
                    })
                    st.rerun()

            with tab_recent:
                if _log:
                    hist_html = ""
                    for item in reversed(_log):
                        note = f" — &ldquo;{item['note']}&rdquo;" if item["note"] else ""
                        hist_html += (
                            "<div style='padding:6px 0; border-bottom:1px dashed #3A3A48; font-size:0.9rem;'>"
                            f"<span style='color:#8A8A98;'>{item['date']}</span> · "
                            f"<span style='color:#E0E0E0;'>{item['outcome']}</span>"
                            f"<span style='color:#B0B0B8;'>{note}</span></div>"
                        )
                    st.markdown(hist_html, unsafe_allow_html=True)
                else:
                    st.markdown("<div style='color:#8A8A98; font-size:0.9rem;'>No actions logged yet.</div>", unsafe_allow_html=True)

        # ==========================================
        # LIVE CHAT SECTION (DYNAMIC APPEARANCE)
        # ==========================================
        st.markdown('<div class="rmc-section-title"><span>Live Strategy Chat</span></div>', unsafe_allow_html=True)

        chat_key = f"chat_{customer['CustomerID']}"

        # Initialize empty chat
        if chat_key not in st.session_state:
            st.session_state[chat_key] = []

        # Only render the chat box IF there are messages
        if len(st.session_state[chat_key]) > 0:
            chat_container = st.container(height=260, border=True)
            with chat_container:

                # Render conversation history as a SINGLE markdown block.
                # Rendering each message via its own st.markdown adds Streamlit's
                # default inter-element gap on top of our margins (the "dangling"
                # empty space), and the old float:right layout staggered the
                # bubbles. One flex column controlled purely by our CSS fixes both.
                history_html = '<div style="display: flex; flex-direction: column; gap: 12px;">'
                for msg in st.session_state[chat_key]:
                    if msg["role"] == "user":
                        history_html += (
                            '<div style="display: flex; flex-direction: column; align-items: flex-end;">'
                            '<div style="color: #A0A0B0; font-size: 0.85rem; margin-bottom: 4px;">RM Input</div>'
                            '<div style="background-color: #2E2E38; padding: 10px 14px; border-radius: 6px; '
                            'border: 1px solid #4A4A58; max-width: 85%; line-height: 1.5; text-align: left;">'
                            f'{msg["content"]}</div></div>'
                        )
                    else:
                        history_html += (
                            '<div style="display: flex; flex-direction: column; align-items: flex-start;">'
                            '<div style="color: #FFE600; font-size: 0.85rem; font-weight: bold; margin-bottom: 4px;">RM Copilot</div>'
                            '<div style="background-color: #1A1A24; padding: 10px 14px; border-radius: 6px; '
                            'border: 1px solid #3A3A48; max-width: 85%; line-height: 1.5;">'
                            f'{msg["content"]}</div></div>'
                        )
                history_html += '</div>'
                st.markdown(history_html, unsafe_allow_html=True)

                # --- AGGRESSIVE INVISIBLE JS AUTO-SCROLL SNIPPET ---
                components.html(
                    """
                    <script>
                        const doc = window.parent.document;
                        function scrollToBottom() {
                            const scrollables = doc.querySelectorAll('div[data-testid="stVerticalBlock"]');
                            scrollables.forEach(el => {
                                if (window.getComputedStyle(el).overflowY === 'auto' || window.getComputedStyle(el).overflowY === 'scroll') {
                                    el.scrollTop = el.scrollHeight;
                                }
                            });
                        }
                        // Execute immediately on render
                        scrollToBottom();
                        // Set an interval to keep scrolling down while the AI is streaming text
                        const scroller = setInterval(scrollToBottom, 100);
                        setTimeout(() => clearInterval(scroller), 10000); // Stop checking after 10 seconds
                    </script>
                    """,
                    height=0
                )

                # REALISTIC WORD-BY-WORD STREAMING LOGIC
                if st.session_state[chat_key][-1]["role"] == "user":
                    with st.spinner("RM Copilot is generating strategy..."):
                        time.sleep(0.5)

                    last_prompt = st.session_state[chat_key][-1]["content"].lower()

                    # --- WHOLE-WORD INTENT MATCHING ---
                    # Tokenize into a set of words so we match "no" the word, not the
                    # substring inside "now"/"know", and "hi" the word, not "this".
                    words = set(re.findall(r"[a-z']+", last_prompt))

                    def has(*targets):
                        return bool(set(targets) & words)

                    is_wealth = "Wealth" in customer['Recommendation']
                    is_retention = customer["Value_At_Risk"] > 0

                    # Pitch / script request (checked before greeting so "hi, give me a
                    # pitch" routes to the pitch, not the greeting).
                    if has("pitch", "script", "how"):
                        if is_retention:
                            full_reply = ("This is a retention call, not a sale, so lead with service. Suggested script: 'Hi, I'm reaching out because your fixed deposit matures on "
                                          f"{customer['Maturity_Date']} and I wanted to make sure you get our best renewal rate before it does. "
                                          "I can also set up an auto-sweep so any idle balance keeps earning. Shall I walk you through the options?' "
                                          "<br><br> Move early, the window closes at maturity. Want help if they mention a competitor's rate?")
                        elif is_wealth:
                            full_reply = ("This client is an active investor through an external platform, so lead with that shared context openly, transparency builds more trust than discretion. "
                                          "Suggested script: 'Hi, as your relationship manager I review our HNI clients periodically and noticed you're an active investor. "
                                          "I'd love to walk you through our wealth management dashboard, it lets you manage direct mutual funds and equity alongside your banking in one place, often at lower cost than standalone platforms.' "
                                          "<br><br> Want help handling fee-comparison questions?")
                        else:
                            full_reply = ("Lead with the observed behavior honestly. Suggested script: 'I noticed you often reach your card limit before month-end and make manual payments to free up capacity. "
                                          "Since your repayment history is strong, you may qualify for a higher limit so you don't have to do that, and I can walk you through keeping utilization healthy.' "
                                          "<br><br> Before offering, confirm the enhancement fits the client's income and DTI so responsible-lending checks pass first. Anything else?")

                    # Objection handling
                    elif has("security", "fraud", "pricing", "objection", "pushback", "fee", "fees", "rate", "competitor"):
                        if is_retention:
                            full_reply = ("If they cite a competitor's rate, acknowledge it and compete on total relationship value. "
                                          "Suggested response: 'That's a fair rate to compare against. I can request a preferential renewal rate for you given your tenure with us, "
                                          "and unlike a standalone FD elsewhere, your funds stay linked to your existing banking with instant liquidity and the auto-sweep. Let me see what rate I can get approved.' "
                                          "<br><br> Shall I log the renewal request and a rate-approval task?")
                        elif is_wealth:
                            full_reply = ("For fee-sensitive clients, be upfront about the value rather than hiding the cost difference. "
                                          "Suggested response: 'Some platforms are cheaper for pure self-service. What we add is a dedicated advisor and regular portfolio reviews. "
                                          "If that's not useful to you right now, our zero-commission direct funds match the market, happy to lay out both so you can decide.' "
                                          "<br><br> Shall we document this strategy in the CRM?")
                        else:
                            full_reply = ("Reassure on controls transparently. Suggested response: 'A higher limit comes with zero-liability fraud protection, "
                                          "and you can set your own daily transaction caps in the app, so the extra capacity is there only when you choose to use it, with no obligation to spend up to it.' "
                                          "<br><br> Shall we proceed with drafting the call summary?")

                    # Greeting
                    elif has("hello", "hi", "hey"):
                        full_reply = "Hello! I am your RM Copilot. How can I assist you with this customer's profile today?"

                    # Closing / no further action
                    elif has("no", "nope", "nothing", "done"):
                        full_reply = "Understood. Good luck with your client call! Let me know if you need any further analysis later."

                    # Fallback
                    else:
                        full_reply = "I am actively monitoring the client's telemetry. I can help you draft a pitch script, handle customer pushback, or analyze their spend velocity. How would you like to proceed?"

                    stream_placeholder = st.empty()
                    partial_text = ""

                    for word in full_reply.split():
                        partial_text += word + " "
                        stream_placeholder.markdown(f'<div style="display: flex; flex-direction: column; align-items: flex-start;"><div style="color: #FFE600; font-size: 0.85rem; font-weight: bold; margin-bottom: 4px;">RM Copilot</div><div style="background-color: #1A1A24; padding: 10px 14px; border-radius: 6px; border: 1px solid #3A3A48; max-width: 85%; line-height: 1.5;">{partial_text}▌</div></div>', unsafe_allow_html=True)
                        time.sleep(0.08)

                    stream_placeholder.markdown(f'<div style="display: flex; flex-direction: column; align-items: flex-start;"><div style="color: #FFE600; font-size: 0.85rem; font-weight: bold; margin-bottom: 4px;">RM Copilot</div><div style="background-color: #1A1A24; padding: 10px 14px; border-radius: 6px; border: 1px solid #3A3A48; max-width: 85%; line-height: 1.5;">{partial_text}</div></div>', unsafe_allow_html=True)

                    st.session_state[chat_key].append({"role": "assistant", "content": full_reply})
                    st.rerun()
        else:
            # Clean empty state (No box rendered initially)
            st.markdown("<p style='color: #A0A0B0; font-size: 0.95rem; margin-top: 10px; margin-bottom: 40px;'>RM Copilot is standing by. Type a message below to begin the strategy session...</p>", unsafe_allow_html=True)

        # Input field rendered INSIDE col_intel so it matches the chat column width.
        # Modern Streamlit (>=1.39) renders st.chat_input inline when nested in a
        # column instead of pinning it full-width at the bottom of the app, which is
        # what caused the input bar to be wider than the chat bubbles.
        if prompt := st.chat_input("Ask RM Copilot..."):
            st.session_state[chat_key].append({"role": "user", "content": prompt})
            st.rerun()