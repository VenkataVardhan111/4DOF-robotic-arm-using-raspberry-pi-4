import streamlit as st
import time
import json
import os

# --- 1. CONFIGURATION AND DATA ---

# File used for communication between the frontend and the backend script.
STATUS_FILE = "wifi_status.json" 
ASSET_DIR = "assets"

# Wi-Fi Configuration
WIFI_SSID = "raspberry pi"
WIFI_PASSWORD = "12345678"

# Placeholder assets - Ensure these exist in your 'assets' folder
QR_CODE_IMAGE = os.path.join(ASSET_DIR, "wifi_qr_code.png") 

# Perfume Database (Videos Removed as requested)
PERFUMES = {
    "Rose Petals": {
        "price": 1999,
        "image_path": os.path.join(ASSET_DIR, "rose_petals_img.jpg"),
        "description": "A light and elegant floral scent."
    },
    "Ocean Breeze": {
        "price": 2499,
        "image_path": os.path.join(ASSET_DIR, "ocean_breeze_img.jpg"),
        "description": "A fresh and invigorating aquatic aroma."
    },
    "Vanilla Dream": {
        "price": 2800, 
        "image_path": os.path.join(ASSET_DIR, "vanilla_img.jpg"), 
        "description": "Sweet, comforting, and warm."
    },
    "Citrus Zest": {
        "price": 1500, 
        "image_path": os.path.join(ASSET_DIR, "citrus_img.jpg"), 
        "description": "Sharp, energetic, and bright."
    },
    "Night Bloom": {
        "price": 3500, 
        "image_path": os.path.join(ASSET_DIR, "night_bloom_img.jpg"), 
        "description": "Rich, mysterious, and intense."
    },
    "Green Tea": {
        "price": 1850, 
        "image_path": os.path.join(ASSET_DIR, "green_tea_img.jpg"), 
        "description": "Clean, refreshing, and subtle."
    },
}

# --- 2. SESSION STATE & FLOW CONTROL ---

if 'page' not in st.session_state:
    st.session_state.page = 'catalog'
    st.session_state.selected_perfume = None

def navigate_to(page, perfume_key=None):
    """Change the current page view."""
    st.session_state.page = page
    if perfume_key:
        st.session_state.selected_perfume = perfume_key
    st.rerun()

def reset_app():
    """Reset to the main catalog and clear connection status."""
    st.session_state.page = 'catalog'
    st.session_state.selected_perfume = None
    
    # Reset the status file to waiting
    try:
        with open(STATUS_FILE, 'w') as f:
            json.dump({"timestamp": time.time(), "status": "WAITING", "message": "Ready for new user."}, f)
    except Exception as e:
        print(f"Error resetting status file: {e}")
    
    st.rerun()

# --- 3. THEME/CSS STYLING ---

pink_css = """
<style>
    /* Global Styling */
    .stApp { background-color: #FFFFFF; font-family: 'Inter', sans-serif; }

    /* Header/Title */
    .stApp h1 { color: #E91E63; margin-bottom: 20px; }

    /* Button Styling */
    .stButton>button {
        background-color: #F48FB1;
        color: white;
        border-radius: 10px;
        border: none;
        padding: 10px 24px;
        font-weight: bold;
        transition: background-color 0.3s, transform 0.1s;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .stButton>button:hover { background-color: #E91E63; }

    /* Container/Card Styling */
    .stContainer {
        background-color: #FEF7F9;
        border-radius: 15px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 4px 12px 0 rgba(233, 30, 99, 0.1);
        text-align: center;
    }

    /* Wi-Fi Info Box */
    .wifi-box {
        background-color: #E3F2FD;
        border: 2px solid #2196F3;
        color: #0D47A1;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
        text-align: center;
    }

    /* Status Display Text */
    .status-text {
        font-size: 1.5em;
        font-weight: 600;
        color: #E91E63;
        margin-top: 15px;
        padding: 10px;
        border-radius: 8px;
        background-color: #ffebee;
        text-align: center;
    }
</style>
"""
st.markdown(pink_css, unsafe_allow_html=True)


# --- 4. WI-FI STATUS HELPER ---

def check_wifi_status():
    """Reads the status file updated by the backend listener."""
    try:
        if not os.path.exists(STATUS_FILE):
            # Create the file if it doesn't exist to prevent crashes
            with open(STATUS_FILE, 'w') as f:
                json.dump({"status": "WAITING", "message": "Initializing..."}, f)
            return {"status": "WAITING", "timestamp": time.time(), "message": "Initializing..."}
            
        with open(STATUS_FILE, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {"status": "WAITING", "timestamp": time.time(), "message": "Reading..."}
    except Exception as e:
        return {"status": "ERROR", "timestamp": time.time(), "message": str(e)}

# --- 5. PAGE FUNCTIONS ---

def catalog_page():
    st.title("💖 Perfume Dispenser")
    st.markdown("### Select Your Scent")
    st.markdown("---")

    cols = st.columns(3) 

    for i, (name, data) in enumerate(PERFUMES.items()):
        with cols[i % 3]: 
            try:
                with st.container(border=True):
                    # Image Handling
                    if os.path.exists(data["image_path"]):
                        st.image(data["image_path"], caption=name, use_column_width=True)
                    else:
                        st.image("https://placehold.co/400x300/F48FB1/FFFFFF?text=Perfume", caption=name, use_column_width=True)
                    
                    st.subheader(name)
                    st.write(f"**Price:** ₹ {data['price']:,.2f}")
                    st.caption(data['description'])
                    
                    st.button(
                        "Dispense",
                        key=f"select_{name}",
                        on_click=navigate_to,
                        args=('payment', name)
                    )
            except Exception as e:
                st.error(f"Error: {e}")

def payment_page():
    perfume_name = st.session_state.selected_perfume
    data = PERFUMES[perfume_name]
    
    st.title(f"💳 Payment: {perfume_name}")
    st.markdown("---")
    
    col1, col2 = st.columns([1, 1])

    with col1:
        st.info("Step 1: Connect to the Machine")
        # Display Wi-Fi Credentials
        st.markdown(f"""
        <div class="wifi-box">
            <strong>SSID:</strong> {WIFI_SSID}<br>
            <strong>Password:</strong> {WIFI_PASSWORD}
        </div>
        """, unsafe_allow_html=True)
        
        if os.path.exists(QR_CODE_IMAGE):
            st.image(QR_CODE_IMAGE, caption="Scan to Connect to Wi-Fi", width=250)
        else:
            st.image("https://placehold.co/250x250/2196F3/FFFFFF?text=Wi-Fi+QR", caption="QR Asset Missing", width=250)

    with col2:
        st.info("Step 2: Payment Confirmation")
        st.write(f"**Amount Due:** ₹ {data['price']:,.2f}")
        st.write("Join the network to confirm payment.")
        
        status_placeholder = st.empty()
        st.markdown("---")
        st.button("Cancel", on_click=reset_app)

    # --- POLLING LOOP ---
    
    polling_count = 0
    
    while st.session_state.page == 'payment':
        status_data = check_wifi_status()
        current_status = status_data.get("status", "WAITING")
        
        html_content = ""

        if current_status == "CONNECTED":
            html_content = f'<div class="status-text" style="background-color: #e8f5e9; color: #4CAF50;">✅ Connected! Payment Verified.</div>'
            status_placeholder.markdown(html_content, unsafe_allow_html=True)
            time.sleep(2) 
            st.session_state.page = 'dispensing' 
            st.rerun()
            break 
        
        elif current_status == "WAITING":
            dots = "." * (polling_count % 4)
            html_content = f'<div class="status-text">📡 Waiting for device connection{dots}</div>'
            polling_count += 1
            
        else:
            html_content = f'<div class="status-text" style="background-color: #fff3e0; color: #E65100;">Status: {current_status}</div>'
        
        status_placeholder.markdown(html_content, unsafe_allow_html=True)
        time.sleep(1)

def dispensing_page():
    perfume_name = st.session_state.selected_perfume
    data = PERFUMES[perfume_name]
    
    st.balloons()
    st.title(f"🎉 Dispensing {perfume_name}")
    st.success("Payment Received via Hotspot Connection.")
    st.info("Please wait while the machine sprays your scent.")

    # Show Image instead of video
    if os.path.exists(data["image_path"]):
        st.image(data["image_path"], caption=f"{perfume_name} Dispensed", width=400)
    else:
        st.image("https://placehold.co/400x300/F48FB1/FFFFFF?text=Dispensing+Complete", width=400)
    
    st.markdown("---")
    st.button("Finish & Reset", on_click=reset_app)

# --- 6. MAIN EXECUTION ---

if st.session_state.page == 'catalog':
    catalog_page()
elif st.session_state.page == 'payment':
    payment_page()
elif st.session_state.page == 'dispensing':
    dispensing_page()
