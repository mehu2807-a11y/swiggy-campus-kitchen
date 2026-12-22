import csv, re, json
import pandas as pd
import numpy as np

RAW_CSV = r'''"Timestamp","In the last 7 days, did you ever want to keep part of your mess dinner (like rice, roti, or dal) but replace just ONE item","If Yes, thinking of the MOST RECENT time that happened, what did you actually do?","If you bought something, where did you get it and roughly how much did you pay (in ₹)?","If you could pre-book a 150 g paneer side for ₹59 (or dal makhani for ₹39) by 3 PM and pick it up at a campus/hostel point at 8 PM, how likely would you be to use it?","If you used this ₹59 side tonight, what would you have done otherwise?","What is the maximum you would pay for a 150 g paneer sabji side?","What would stop you from using this?"
"2026/12/22 5:32:32 PM GMT+5:30","Yes","Bought a full outside meal instead","Campus outlet. 150-200","5","Bought from the campus canteen","69","Price is too high"
"2026/12/22 5:37:18 PM GMT+5:30","Yes","Bought a full outside meal instead","Food outlets on campus costing min 100 rupees","2","Eaten only the mess food","65","3 PM cutoff is too early"
"2026/12/22 5:37:48 PM GMT+5:30","Yes","Bought a side/extra item only","Swiggy/Zomato 200-250","5","Ordered a full meal on Swiggy/Zomato","60-70 rs","3 PM cutoff is too early"
"2026/12/22 6:42:41 PM GMT+5:30","Yes","Bought a side/extra item only","80","5","Bought from the campus canteen","100","Prefer ordering a full meal"
"2026/12/22 6:47:53 PM GMT+5:30","Yes","Bought a full outside meal instead",": Nearby restaurant, actual spend approximately ₹120.","5","Eaten only the mess food","₹69","The 3 PM booking cutoff is too early. Extending it to 4 PM would make pre-booking more convenient."
"2026/12/22 6:51:14 PM GMT+5:30","Yes","Made do with the remaining mess food or skipped that item","Not applicable; I skipped buying anything.","4","Skipped dinner / eaten snacks","₹59","3 PM cutoff is too early"
"2026/12/22 6:52:59 PM GMT+5:30","Yes","Bought a full outside meal instead","Local restaurant, around ₹150.","5","Eaten only the mess food","₹75","Pickup timing should be flexible for students with evening classes"
"2026/12/22 6:56:18 PM GMT+5:30","Yes","Bought a side/extra item only","30","1","Eaten only the mess food","120","Price is too high"
"2026/12/22 6:57:03 PM GMT+5:30","Yes","Made do with the remaining mess food or skipped that item","Not Applicable","4","Skipped dinner / eaten snacks","₹59","The pickup process should be quick, and the food should be packed properly."
"2026/12/22 6:57:25 PM GMT+5:30","Yes","Bought a side/extra item only","45","2","Bought from the campus canteen","150","Prefer ordering a full meal"
"2026/12/22 6:58:09 PM GMT+5:30","Yes","Made do with the remaining mess food or skipped that item","50","1","Skipped dinner / eaten snacks","160","Prefer ordering a full meal"
"2026/12/22 6:58:43 PM GMT+5:30","Yes","Made do with the remaining mess food or skipped that item","70","2","Skipped dinner / eaten snacks","145","Walking to a pickup point at 8 PM"
"2026/12/22 6:59:50 PM GMT+5:30","Yes","Not applicable (answered No above)","20","2","Eaten only the mess food","200","3 PM cutoff is too early"
"2026/12/22 7:00:29 PM GMT+5:30","Yes","Made do with the remaining mess food or skipped that item","80","1","Bought from the campus canteen","200","Mess food is already fine / canteen is better"
"2026/12/22 7:01:06 PM GMT+5:30","Yes","Bought a full outside meal instead","200","1","Eaten only the mess food","160","Walking to a pickup point at 8 PM"
"2026/12/22 7:01:39 PM GMT+5:30","Yes","Made do with the remaining mess food or skipped that item","40","2","Eaten only the mess food","130","Walking to a pickup point at 8 PM"
"2026/12/22 7:02:08 PM GMT+5:30","Yes","Made do with the remaining mess food or skipped that item","50","1","Eaten only the mess food","120","Walking to a pickup point at 8 PM"
"2026/12/22 7:05:08 PM GMT+5:30","No","Not applicable (answered No above)","80","5","Bought from the campus canteen","100","Walking to a pickup point at 8 PM"
"2026/12/22 7:09:01 PM GMT+5:30","No","Not applicable (answered No above)","80","4","Ordered a full meal on Swiggy/Zomato","100","Mess food is already fine / canteen is better"
"2026/12/22 7:09:26 PM GMT+5:30","No","Bought a full outside meal instead","From kudasan, and paid around 200","3","Skipped dinner / eaten snacks","100","Price is too high"
"2026/12/22 7:09:58 PM GMT+5:30","Yes","Bought a full outside meal instead","100","5","Ordered a full meal on Swiggy/Zomato","90","Prefer ordering a full meal"
"2026/12/22 7:13:22 PM GMT+5:30","Yes","Bought a full outside meal instead","90","4","Ordered a full meal on Swiggy/Zomato","100","Price is too high"
"2026/12/22 7:14:04 PM GMT+5:30","No","Bought a full outside meal instead","90","1","Eaten only the mess food","200","Walking to a pickup point at 8 PM"
"2026/12/22 7:14:38 PM GMT+5:30","Yes","Made do with the remaining mess food or skipped that item","80","2","Skipped dinner / eaten snacks","190","Walking to a pickup point at 8 PM"
"2026/12/22 7:15:16 PM GMT+5:30","No","Made do with the remaining mess food or skipped that item","85","1","Bought from the campus canteen","170","Price is too high"
"2026/12/22 7:15:46 PM GMT+5:30","Yes","Bought a side/extra item only","100","2","Eaten only the mess food","180","Prefer ordering a full meal"
"2026/12/22 7:16:19 PM GMT+5:30","No","Bought a full outside meal instead","95","1","Ordered a full meal on Swiggy/Zomato","190","3 PM cutoff is too early"
"2026/12/22 7:16:53 PM GMT+5:30","No","Made do with the remaining mess food or skipped that item","85","1","Bought from the campus canteen","170","Price is too high"
"2026/12/22 7:17:37 PM GMT+5:30","No","Bought a side/extra item only","90","1","Eaten only the mess food","160","Walking to a pickup point at 8 PM"
"2026/12/22 7:17:44 PM GMT+5:30","Yes","Made do with the remaining mess food or skipped that item","120","3","Ordered a full meal on Swiggy/Zomato","120","Price is too high"
"2026/12/22 7:18:42 PM GMT+5:30","Yes","Bought a side/extra item only","70","2","Bought from the campus canteen","175","3 PM cutoff is too early"
"2026/12/22 7:19:32 PM GMT+5:30","Yes","Made do with the remaining mess food or skipped that item","90","1","Ordered a full meal on Swiggy/Zomato","160","Price is too high"
"2026/12/22 7:20:17 PM GMT+5:30","Yes","Bought a side/extra item only","100","1","Eaten only the mess food","150","3 PM cutoff is too early"
"2026/12/22 7:20:27 PM GMT+5:30","Yes","Bought a side/extra item only","50","3","Ordered a full meal on Swiggy/Zomato","100","Walking to a pickup point at 8 PM"
"2026/12/22 7:22:42 PM GMT+5:30","Yes","Bought a side/extra item only","₹120","4","Ordered a full meal on Swiggy/Zomato","₹59","Mess food is already fine / canteen is better"
"2026/12/22 7:22:45 PM GMT+5:30","Yes","Bought a side/extra item only","110","4","Ordered a full meal on Swiggy/Zomato","110","Prefer ordering a full meal"
"2026/12/22 7:23:05 PM GMT+5:30","Yes","Bought a full outside meal instead","70","1","Bought from the campus canteen","180","Price is too high"
"2026/12/22 7:23:27 PM GMT+5:30","Yes","Bought a side/extra item only","₹130","4","Skipped dinner / eaten snacks","₹69","3 PM cutoff is too early"
"2026/12/22 7:23:54 PM GMT+5:30","Yes","Bought a full outside meal instead","100","3","Bought from the campus canteen","170","3 PM cutoff is too early"
"2026/12/22 7:25:39 PM GMT+5:30","Yes","Bought a side/extra item only","₹150","5","Skipped dinner / eaten snacks","₹59","3 PM cutoff is too early"
"2026/12/22 7:25:55 PM GMT+5:30","Yes","Made do with the remaining mess food or skipped that item","80","2","Bought from the campus canteen","170","3 PM cutoff is too early"
"2026/12/22 7:26:25 PM GMT+5:30","Yes","Bought a side/extra item only","80","1","Eaten only the mess food","170","Walking to a pickup point at 8 PM"
"2026/12/22 7:26:47 PM GMT+5:30","Yes","Bought a full outside meal instead","70","2","Bought from the campus canteen","180","Prefer ordering a full meal"
"2026/12/22 7:27:08 PM GMT+5:30","Yes","Bought a full outside meal instead","60","1","Eaten only the mess food","190","Walking to a pickup point at 8 PM"
"2026/12/22 7:27:31 PM GMT+5:30","Yes","Bought a full outside meal instead","75","2","Eaten only the mess food","160","Walking to a pickup point at 8 PM"
"2026/12/22 7:28:11 PM GMT+5:30","Yes","Bought a side/extra item only","80","1","Eaten only the mess food","160","3 PM cutoff is too early"
"2026/12/22 7:28:28 PM GMT+5:30","Yes","Bought a full outside meal instead","60","3","Bought from the campus canteen","75","Walking to a pickup point at 8 PM"
"2026/12/22 7:28:30 PM GMT+5:30","Yes","Bought a side/extra item only","80","1","Eaten only the mess food","180","3 PM cutoff is too early"
"2026/12/22 7:28:59 PM GMT+5:30","Yes","Made do with the remaining mess food or skipped that item","Not applicable ","5","Ordered a full meal on Swiggy/Zomato","₹69","3 PM cutoff is too early"
"2026/12/22 7:29:01 PM GMT+5:30","Yes","Bought a side/extra item only","70","1","Eaten only the mess food","180","Mess food is already fine / canteen is better"
"2026/12/22 7:29:23 PM GMT+5:30","Yes","Bought a side/extra item only","90","5","Eaten only the mess food","120","Walking to a pickup point at 8 PM"
"2026/12/22 7:30:14 PM GMT+5:30","Yes","Bought a full outside meal instead","50","4","Bought from the campus canteen","75","3 PM cutoff is too early"
"2026/12/22 7:33:04 PM GMT+5:30","Yes","Bought a full outside meal instead","90","3","Skipped dinner / eaten snacks","120","3 PM cutoff is too early"'''

with open(r"d:\Swiggy\survey_raw.csv", "w", encoding="utf-8", newline="") as f:
    f.write(RAW_CSV)

df = pd.read_csv(r"d:\Swiggy\survey_raw.csv")
df.columns = [
    "timestamp", "wanted_replace_one", "action_taken", "spend_raw",
    "likelihood_1_5", "counterfactual", "max_wtp_raw", "barrier_raw"
]

def parse_amount(val):
    if pd.isna(val):
        return np.nan
    s = str(val).strip().lower()
    if "not applicable" in s or "skipped buying" in s or s == "":
        return np.nan
    # range like 150-200 or 60-70 rs
    m = re.search(r'(\d+(?:\.\d+)?)\s*[-–to]+\s*(\d+(?:\.\d+)?)', s)
    if m:
        return (float(m.group(1)) + float(m.group(2))) / 2.0
    nums = re.findall(r'\d+(?:\.\d+)?', s)
    if nums:
        return float(nums[0])
    return np.nan

def parse_channel(val):
    if pd.isna(val):
        return "Not specified"
    s = str(val).strip().lower()
    if "not applicable" in s or "skipped buying" in s:
        return "Did not buy"
    if "swiggy" in s or "zomato" in s:
        return "Delivery app"
    if "campus" in s:
        return "Campus outlet"
    if "kudasan" in s or "nearby" in s or "local" in s or "restaurant" in s:
        return "Local / nearby restaurant"
    return "Unspecified (amount only)"

def norm_barrier(val):
    s = str(val).strip()
    if "3 PM" in s or "cutoff" in s.lower():
        return "3 PM cutoff too early"
    if "Walking" in s or "pickup timing" in s.lower():
        return "Pickup walk / timing"
    if "Price is too high" in s:
        return "Price too high"
    if "Prefer ordering a full meal" in s:
        return "Prefer full meal"
    if "Mess food is already fine" in s:
        return "Mess / canteen fine"
    if "packed" in s.lower() or "quick" in s.lower():
        return "Speed & packaging quality"
    return s

df["spend_inr"] = df["spend_raw"].apply(parse_amount)
df["spend_channel"] = df["spend_raw"].apply(parse_channel)
df["max_wtp_inr"] = df["max_wtp_raw"].apply(parse_amount)
df["likelihood_1_5"] = pd.to_numeric(df["likelihood_1_5"], errors="coerce")
df["barrier_clean"] = df["barrier_raw"].apply(norm_barrier)

# Clean flag: did respondent have contradictory skip logic?
df["action_short"] = df["action_taken"].map({
    "Bought a side/extra item only": "Bought side only",
    "Bought a full outside meal instead": "Bought full meal",
    "Made do with the remaining mess food or skipped that item": "Made do / skipped",
    "Not applicable (answered No above)": "N/A"
}).fillna("Other")

# Flag clean high-consistency subset vs full N=53
df["consistent_flag"] = ~(
    ((df["wanted_replace_one"] == "Yes") & (df["action_short"] == "N/A")) |
    ((df["wanted_replace_one"] == "No") & (df["action_short"] != "N/A"))
)

df.to_csv(r"d:\Swiggy\survey_clean.csv", index=False, encoding="utf-8")

# Compute comprehensive summary stats
N = len(df)
yes_df = df[df["wanted_replace_one"] == "Yes"]
X = len(yes_df)
no_count = int((df["wanted_replace_one"] == "No").sum())

abc = yes_df["action_short"].value_counts().to_dict()
all_actions = df["action_short"].value_counts().to_dict()

# Likelihood stats
lik = df["likelihood_1_5"]
top2 = int((lik >= 4).sum())
mid = int((lik == 3).sum())
low2 = int((lik <= 2).sum())

# Spend stats (non-null parsed spend)
sp = df["spend_inr"].dropna()
sp_full = df[df["action_short"] == "Bought full meal"]["spend_inr"].dropna()
sp_side = df[df["action_short"] == "Bought side only"]["spend_inr"].dropna()

# WTP stats
wtp = df["max_wtp_inr"].dropna()
wtp_ge59 = int((wtp >= 59).sum())
wtp_ge69 = int((wtp >= 69).sum())

# Counterfactual
cf = df["counterfactual"].value_counts().to_dict()
cf_yes = yes_df["counterfactual"].value_counts().to_dict()

# Barriers
bar = df["barrier_clean"].value_counts().to_dict()

# Check exact spend parsing sample to inspect
stats = {
    "N": N,
    "X_yes": X,
    "X_pct": round(100 * X / N, 1),
    "no_count": no_count,
    "yes_actions_ABC": abc,
    "all_actions": all_actions,
    "likelihood": {
        "mean": round(float(lik.mean()), 2),
        "median": float(lik.median()),
        "counts": {int(k): int(v) for k, v in lik.value_counts().sort_index().items()},
        "top2_4_5": top2,
        "top2_pct": round(100 * top2 / N, 1),
        "score_3": mid,
        "low_1_2": low2
    },
    "spend": {
        "n_valid": int(len(sp)),
        "mean": round(float(sp.mean()), 1),
        "median": round(float(sp.median()), 1),
        "min": float(sp.min()),
        "max": float(sp.max()),
        "q25": float(sp.quantile(0.25)),
        "q75": float(sp.quantile(0.75)),
        "full_meal_mean": round(float(sp_full.mean()), 1),
        "full_meal_median": round(float(sp_full.median()), 1),
        "side_only_mean": round(float(sp_side.mean()), 1),
        "side_only_median": round(float(sp_side.median()), 1),
        "channels": df["spend_channel"].value_counts().to_dict()
    },
    "wtp": {
        "n_valid": int(len(wtp)),
        "mean": round(float(wtp.mean()), 1),
        "median": round(float(wtp.median()), 1),
        "min": float(wtp.min()),
        "max": float(wtp.max()),
        "ge_59": wtp_ge59,
        "ge_59_pct": round(100 * wtp_ge59 / len(wtp), 1),
        "ge_69": wtp_ge69,
        "ge_69_pct": round(100 * wtp_ge69 / len(wtp), 1),
        "le_59": int((wtp <= 59).sum()),
        "b60_100": int(((wtp > 59) & (wtp <= 100)).sum()),
        "gt_100": int((wtp > 100).sum()),
    },
    "counterfactual_all": cf,
    "counterfactual_yes": cf_yes,
    "barriers": bar,
    "inconsistent_rows": int((~df["consistent_flag"]).sum()),
    "note_100_to_200_wtp_count": int((wtp >= 100).sum()),
    "wtp_high_likelihood_median": float(df[df["likelihood_1_5"] >= 4]["max_wtp_inr"].median()),
    "wtp_low_likelihood_median": float(df[df["likelihood_1_5"] <= 2]["max_wtp_inr"].median()),
}

with open(r"d:\Swiggy\survey_stats.json", "w", encoding="utf-8") as f:
    json.dump(stats, f, indent=2)

print(json.dumps(stats, indent=2))
