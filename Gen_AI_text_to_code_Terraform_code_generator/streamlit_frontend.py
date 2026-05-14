# ============================================================
# TERRAFORM CODE GENERATOR — STREAMLIT FRONTEND
#
# Install:  pip install streamlit requests
# Run:      streamlit run app.py
# ============================================================

import re
import json
import requests
import streamlit as st

# ── API Gateway URL ───────────────────────────────────────────────────────────
API_URL = "https://ojl71aj7lc.execute-api.us-east-1.amazonaws.com/dev/iac"

# ── Clean Raw Response ────────────────────────────────────────────────────────
def clean_terraform_code(raw):
    if isinstance(raw, str):
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                raw = parsed.get("body") or parsed.get("terraform_code") or parsed.get("response") or raw
        except Exception:
            pass

    raw = raw.replace("\\n", "\n")
    raw = raw.replace('\\"', '"')
    raw = re.sub(r"```hcl\s*", "", raw)
    raw = re.sub(r"```\s*", "", raw)
    raw = raw.strip()
    return raw


# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title = "Terraform Code Generator",
    page_icon  = "🏗️",
    layout     = "centered"
)

# ── Title & Cloud Badges ──────────────────────────────────────────────────────
st.title("🏗️ Terraform Code Generator")

st.markdown("""
    <div style="display: flex; gap: 10px; margin-bottom: 8px;">
        <span style="background-color:#FF9900; color:black; padding:4px 12px; border-radius:20px; font-weight:700; font-size:0.85rem;">☁️ AWS</span>
        <span style="background-color:#008AD7; color:white; padding:4px 12px; border-radius:20px; font-weight:700; font-size:0.85rem;">☁️ Azure</span>
        <span style="background-color:#34A853; color:white; padding:4px 12px; border-radius:20px; font-weight:700; font-size:0.85rem;">☁️ GCP</span>
    </div>
    <p style="color:gray; font-size:0.9rem;">Generate production-ready Terraform code for any cloud using AI.</p>
""", unsafe_allow_html=True)

st.divider()

# ── Prompt Input ──────────────────────────────────────────────────────────────
prompt = st.text_area(
    "What do you want me to generate?",
    height      = 120,
    placeholder = "Example: Generate terraform code for an S3 bucket on AWS"
)

# ── Generate Button ───────────────────────────────────────────────────────────
if st.button("Generate Terraform Code", type="primary", use_container_width=True):

    if not prompt.strip():
        st.error("Please enter a requirement.")

    else:
        with st.spinner("Generating Terraform code..."):
            try:
                response = requests.post(
                    API_URL,
                    json    = {"prompt": prompt},
                    headers = {"Content-Type": "application/json"},
                    timeout = 30
                )

                if response.status_code == 200:

                    data = response.json()

                    raw_code = (
                        data.get("body") or
                        data.get("terraform_code") or
                        data.get("response") or
                        str(data)
                    )

                    terraform_code = clean_terraform_code(raw_code)

                    st.success("Code generated successfully!")
                    st.code(terraform_code, language="hcl")

                    st.download_button(
                        label               = "⬇️ Download main.tf",
                        data                = terraform_code,
                        file_name           = "main.tf",
                        mime                = "text/plain",
                        use_container_width = True
                    )

                else:
                    st.error(f"API Error {response.status_code}: {response.text}")

            except requests.exceptions.Timeout:
                st.error("Request timed out. Please try again.")

            except requests.exceptions.ConnectionError:
                st.error("Could not connect to API. Check your internet connection.")

            except Exception as e:
                st.error(f"Error: {str(e)}")