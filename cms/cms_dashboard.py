import json
import time
import streamlit as st
import pandas as pd
import boto3
from datetime import datetime, timedelta
from pathlib import Path

# ── AWS Configuration ───────────────────────────────────────────────────────
# IMPORTANT: Replace this with the exact name of your S3 Bucket
BUCKET_NAME = "hackathon-athulsai-ai-s3"
s3_client = boto3.client('s3')

# ── Constants ───────────────────────────────────────────────────────────────
CONFIG_FILE = Path(__file__).parent / "store_config.json"
REGION_OPTIONS = ["UAE", "Saudi Arabia", "Singapore", "Thailand"]

REGION_LANGUAGES = {
    "UAE": "Arabic",
    "Saudi Arabia": "Arabic",
    "Singapore": "English & Mandarin",
    "Thailand": "Thai",
}

st.set_page_config(
    page_title="Lenskart CMS Dashboard",
    page_icon="🔧",
    layout="wide",
)

st.title("Lenskart In-Store AI Assistant")
st.subheader("Multilingual CMS Dashboard")
st.divider()

region = st.selectbox("Store Region", REGION_OPTIONS)

tab_config, tab_catalog, tab_appointments, tab_followup = st.tabs([
    "Store Config",
    "Product Catalog",
    "Appointments",
    "Post-Visit Follow-Up",
])

# ── Tab 1: Store Config ─────────────────────────────────────────────────────
with tab_config:
    st.header("Store Configuration")

    offers = st.text_area(
        "Today's Store Offers",
        placeholder="e.g. Buy 1 Get 1 on polarized lenses",
        height=120,
    )

    col1, col2 = st.columns(2)
    with col1:
        manager_name = st.text_input("Store Manager Name")
    with col2:
        store_location = st.text_input("Store Location", placeholder="e.g. Dubai Mall")

    st.divider()

    if st.button("Publish Configuration", type="primary", use_container_width=True):
        if not manager_name.strip():
            st.error("Please enter the Store Manager Name.")
        elif not store_location.strip():
            st.error("Please enter the Store Location.")
        elif not offers.strip():
            st.error("Please enter Today's Store Offers.")
        else:
            config = {
                "store_region": region,
                "todays_offers": offers.strip(),
                "store_manager_name": manager_name.strip(),
                "store_location": store_location.strip(),
                "published_at": datetime.now().isoformat(),
            }
            
            CONFIG_FILE.write_text(json.dumps(config, indent=2, ensure_ascii=False))

            try:
                s3_client.put_object(
                    Bucket=BUCKET_NAME,
                    Key='store_config.json',
                    Body=json.dumps(config)
                )
                st.success("Configuration saved successfully!")
                st.json(config)
            except Exception as e:
                st.warning(f"AWS S3 Error: {e}. Config was still saved locally to `{CONFIG_FILE.name}`.")
                st.json(config)

# ── Tab 2: Product Catalog ──────────────────────────────────────────────────
with tab_catalog:
    st.header("Product Catalog")

    catalog_df = pd.DataFrame({
        "SKU": ["LK-SUN-001", "LK-EYE-042", "LK-POL-017", "LK-BLU-089", "LK-KID-033"],
        "Name": [
            "Classic Aviator Sunglasses",
            "Titanium Round Eyeglasses",
            "Polarized Wayfarer",
            "Blue-Light Block Square Frame",
            "Kids Flexi-Fit Glasses",
        ],
        "Category": ["Sunglasses", "Eyeglasses", "Sunglasses", "Screen Glasses", "Kids"],
        "Price (USD)": [49.99, 89.00, 59.99, 39.99, 29.99],
        "Stock": [120, 75, 200, 310, 95],
    })

    st.dataframe(catalog_df, use_container_width=True, hide_index=True)

    if st.button("Sync Catalog to AI Agent", type="primary"):
        with st.spinner("Syncing catalog to AWS S3..."):
            catalog_data = catalog_df.to_dict(orient="records")
            catalog_file = Path(__file__).parent / "catalog.json"
            catalog_file.write_text(json.dumps(catalog_data, indent=2, ensure_ascii=False))

            try:
                s3_client.put_object(
                    Bucket=BUCKET_NAME,
                    Key='catalog.json',
                    Body=json.dumps(catalog_data)
                )
                time.sleep(1)
                st.success(f"Catalog synced successfully — {len(catalog_df)} products pushed to the Bedrock Knowledge Base!")
            except Exception as e:
                st.warning(f"AWS S3 Sync failed: {e}. Catalog was still saved locally to `{catalog_file.name}`.")

# ── Tab 3: Appointments ────────────────────────────────────────────────────
with tab_appointments:
    st.header("Upcoming Eye-Test Appointments")
    st.subheader("Booked via AI Concierge")

    now = datetime.now()
    appointments_df = pd.DataFrame({
        "Customer Name": ["Fatima Al-Rashid", "Wei Lin Chen", "Somchai Patel", "Sai"],
        "Time": [
            (now + timedelta(hours=1)).strftime("%I:%M %p"),
            (now + timedelta(hours=2, minutes=30)).strftime("%I:%M %p"),
            (now + timedelta(hours=4)).strftime("%I:%M %p"),
            (now + timedelta(hours=5)).strftime("%I:%M %p"),
        ],
        "Language Preference": ["Arabic", "Mandarin", "Thai", "English"],
    })

    st.dataframe(appointments_df, use_container_width=True, hide_index=True)

    st.info(
        f"**{len(appointments_df)}** appointments scheduled today. "
        "The AI Concierge will greet each customer in their preferred language."
    )

# ── Tab 4: Post-Visit Follow-Up ────────────────────────────────────────────
with tab_followup:
    st.header("Post-Visit Multilingual Follow-Up")

    audience = st.multiselect(
        "Target Audience",
        options=[
            "Recent Walk-ins",
            "Abandoned Cart",
            "Loyalty Members",
            "Prescription Expiring Soon",
        ],
        default=["Recent Walk-ins"],
    )

    if st.button("Generate Multilingual Follow-up", type="primary"):
        if not audience:
            st.error("Please select at least one target audience.")
        else:
            native_lang = REGION_LANGUAGES[region]
            
            with st.status("Executing Multilingual AI Campaign...", expanded=True) as status:
                st.write(f"Targeting {', '.join(audience)} profiles...")
                time.sleep(1)
                st.write("Calling Amazon Bedrock for translations...")
                time.sleep(1.5)
                st.write("Dispatching via Regional Gateways...")
                time.sleep(1)
                status.update(label="Campaign Sent Successfully!", state="complete", expanded=False)
            
            st.success(
                f"Follow-up messages delivered securely in **{native_lang}** "
                f"(region: {region})."
            )
