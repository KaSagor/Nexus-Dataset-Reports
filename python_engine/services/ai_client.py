import json
import time
import random
import google.generativeai as genai
from services.keyring_manager import get_api_key
from services.pii_sanitizer import sanitize_sample_rows, bucket_anomalies

def generate_report_narrative(profile: dict, report_type: str, user_prompt: str, language: str = "en") -> str:
    api_key = get_api_key()
    
    if not api_key:
        return build_fallback_narrative(profile, report_type, language)

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
    except Exception as e:
        print(f"[AI] Gemini config error: {e}")
        return build_fallback_narrative(profile, report_type, language)

    clean_sample = sanitize_sample_rows(profile.get("sample_rows", []), [c["name"] for c in profile.get("columns", [])])
    bucketed_anomalies = bucket_anomalies(profile.get("anomalies", []))

    lang_instruction = "English" if language == "en" else "Bengali (বাংলা)"
    
    prompt = f"""
SYSTEM PROMPT:
You are Nexus Dataset Reports' AI analyst — a professional data intelligence engine for insurance and financial companies.
Your output must always be structured in exactly four distinct markdown headers:

1. **Overview** — What this dataset is about and its scope
2. **Key Findings** — The 3-5 most important trends or patterns found
3. **Anomalies & Data Quality** — Flag statistical outliers or missing data issues
4. **Recommendations** — Actionable next steps for executive management

Output language: {lang_instruction}
Output format: Clean markdown, suitable for PDF rendering. Do not use code blocks.

USER PROMPT:
Dataset Metadata:
- Total Rows: {profile.get("row_count")}
- Total Columns: {profile.get("col_count")}
- Report Category: {report_type}
- Column Schema: {json.dumps([{"name": c["name"], "dtype": c["dtype"], "null_pct": c["null_pct"]} for c in profile.get("columns", [])])}
- Anomaly Buckets: {json.dumps(bucketed_anomalies)}
- Sanitized Samples: {json.dumps(clean_sample)}

User Context: {user_prompt or 'Generate executive summary report'}

Generate the structured report now.
"""

    for attempt in range(4):
        try:
            response = model.generate_content(prompt)
            if response and response.text:
                return response.text
        except Exception as err:
            print(f"[AI] Retry {attempt+1}/4 due to: {err}")
            time.sleep((2 ** attempt) + random.uniform(0, 1))

    return build_fallback_narrative(profile, report_type, language)

def build_fallback_narrative(profile: dict, report_type: str, language: str) -> str:
    row_cnt = profile.get("row_count", 0)
    col_cnt = profile.get("col_count", 0)
    anom_cnt = len(profile.get("anomalies", []))

    if language == "bn":
        return f"""### ১. ওভারভিউ (Overview)
এই টেক্সট রিপোর্টটি ডেটাসেটের পরিসংখ্যানগত বিশ্লেষণের ভিত্তিতে তৈরি করা হয়েছে। ডেটাসেটে মোট **{row_cnt:,}** টি সারি এবং **{col_cnt}** টি কলাম রয়েছে।

### ২. মূল পর্যবেক্ষণ (Key Findings)
- ডেটাসেটের কাঠামোগত রূপরেখা সফলভাবে স্ক্যান করা হয়েছে।
- সর্বমোট {col_cnt} টি বৈশিষ্ট্য কলামের ডাটা টাইপ ও ফাঁকা মানের তথ্য রেকর্ড করা হয়েছে।

### ৩. অ্যানোমালি ও ডেটা কোয়ালিটি (Anomalies)
- বিশ্লেষণে মোট **{anom_cnt}** টি পরিসংখ্যানগত আউটলাইয়ার / ব্যতিক্রম চিহ্নিত হয়েছে।

### ৪. সুপারিশ (Recommendations)
- এআই (Gemini) বিশ্লেষণ চালু করতে সেটিংস প্যানেলে আপনার নিজস্ব Gemini API Key কনফিগার করুন।
"""
    else:
        return f"""### 1. Overview
This statistical dataset report was generated automatically. The dataset contains **{row_cnt:,}** records across **{col_cnt}** attributes.

### 2. Key Findings
- Successful structure scanning completed for all columns.
- Data distributions and missing data percentages recorded.

### 3. Anomalies & Data Quality
- A total of **{anom_cnt}** statistical anomalies were flagged using Z-Score & IQR metrics.

### 4. Recommendations
- Configure your Gemini API Key in Settings to unlock AI narrative summaries.
"""
