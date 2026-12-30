import streamlit as st
import requests
import base64
import os
from datetime import datetime, date, time

# FastAPI backend URL
API_URL = "https://fb-real-time.onrender.com"

st.set_page_config(
    page_title="FoodBridge",
    page_icon="🍲",
    layout="wide"
)

# --------------------------------------------------
# LOCAL ROUTE BACKGROUND IMAGES
# --------------------------------------------------
ROUTE_IMAGES = {
    "📊 Dashboard": "images/fd_dash.avif",
    "🍱 Donate Food": "images/donate.webp",
    "🔍 Find Food": "images/find.jpg",
    "📋 Manage Requests": "images/manage.png"
}

# Helper to set local image as full-page background with 70% transparency
def set_bg_image(image_path):
    if os.path.exists(image_path):
        ext = os.path.splitext(image_path)[1].lower().replace(".", "")
        if ext == "jpg":
            ext = "jpeg"
        with open(image_path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode()
        bg_css = f"""
        background-image: linear-gradient(rgba(244, 247, 245, 0.70), rgba(244, 247, 245, 0.70)),
                          url("data:image/{ext};base64,{encoded}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        """
    else:
        bg_css = "background-color: #F4F7F5;"

    st.markdown(f"""
    <style>
        @import url('https://googleapis.com');

        /* Full Page Background with 70% Transparency */
        [data-testid="stAppViewContainer"] {{
            {bg_css}
            font-family: 'Inter', sans-serif !important;
        }}

        [data-testid="stHeader"] {{
            background-color: transparent !important;
        }}

        /* Main Page Headings & Labels */
        [data-testid="stMain"] h1,
        [data-testid="stMain"] h2,
        [data-testid="stMain"] h3,
        [data-testid="stMain"] h4 {{
            font-family: 'Poppins', sans-serif !important;
            color: #0F3D3E !important;
            text-shadow: 0 1px 2px rgba(255, 255, 255, 0.85);
        }}

        [data-testid="stMain"] p,
        [data-testid="stMain"] label {{
            color: #111827 !important;
            font-weight: 500;
        }}

        /* Force All Form Inputs (Text, Number, Date, Time, TextArea) to Clean White + Dark Text */
        [data-testid="stMain"] input,
        [data-testid="stMain"] textarea,
        [data-testid="stMain"] [data-baseweb="input"] > div,
        [data-testid="stMain"] [data-baseweb="textarea"] > div,
        [data-testid="stMain"] [data-baseweb="select"] > div {{
            background-color: #FFFFFF !important;
            color: #111827 !important;
            border: 1.5px solid #94A3B8 !important;
            border-radius: 8px !important;
        }}

        [data-testid="stMain"] input::placeholder,
        [data-testid="stMain"] textarea::placeholder {{
            color: #6B7280 !important;
        }}

        /* Fix Date & Time Picker Text and Icons */
        [data-testid="stDateInput"] input,
        [data-testid="stTimeInput"] input,
        [data-testid="stTimeInput"] div[data-baseweb="select"] span,
        [data-testid="stTimeInput"] div[data-baseweb="select"] div {{
            color: #111827 !important;
            background-color: #FFFFFF !important;
            font-weight: 600 !important;
        }}

        [data-testid="stNumberInput"] button {{
            background-color: #E2E8F0 !important;
            color: #0F3D3E !important;
        }}
        [data-testid="stNumberInput"] button svg {{
            fill: #0F3D3E !important;
        }}
        /* Readable Success, Error, Warning, Info Banners */
        [data-testid="stAlert"],
        [data-testid="stAlert"] > div {{
            background-color: #FFFFFF !important;
            color: #111827 !important;
            border-radius: 12px !important;
            border: 1px solid #CBD5E1 !important;
            border-left: 6px solid #0F3D3E !important;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08) !important;
        }}
        [data-testid="stAlert"] p,
        [data-testid="stAlert"] span,
        [data-testid="stAlert"] div {{
            color: #111827 !important;
            font-weight: 600 !important;
        }}

        /* Left Sidebar: Deep Teal Background + Bright White Text */
        [data-testid="stSidebar"] {{
            background-color: #0F3D3E !important;
        }}
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] .stMarkdown {{
            color: #FFFFFF !important;
        }}

        /* Sidebar Dropdown Box: Clean White with Dark Text */
        [data-testid="stSidebar"] div[data-baseweb="select"] > div {{
            background-color: #FFFFFF !important;
            border: 2px solid #52B788 !important;
            border-radius: 10px !important;
        }}
        [data-testid="stSidebar"] div[data-baseweb="select"] span,
        [data-testid="stSidebar"] div[data-baseweb="select"] div,
        [data-testid="stSidebar"] div[data-baseweb="select"] svg {{
            color: #0F3D3E !important;
            fill: #0F3D3E !important;
            font-weight: 600 !important;
        }}

        /* Metric Card Holders (Dashboard) */
        .metric-card {{
            background: rgba(255, 255, 255, 0.94) !important;
            border-left: 6px solid #0F3D3E;
            border-radius: 14px;
            padding: 20px 22px;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.08);
            margin-bottom: 16px;
        }}
        .metric-card.accent {{
            border-left-color: #E76F51;
        }}
        .metric-title {{
            font-size: 0.9rem;
            font-weight: 700;
            color: #0F3D3E !important;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 6px;
        }}
        .metric-value {{
            font-family: 'Poppins', sans-serif;
            font-size: 2.2rem;
            font-weight: 700;
            color: #111827 !important;
        }}

        /* Food & Request Card Holders */
        .info-card {{
            background: rgba(255, 255, 255, 0.95) !important;
            border-radius: 16px;
            padding: 22px 26px;
            border: 1px solid #D1E2E2;
            border-top: 5px solid #0F3D3E;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.08);
            margin-bottom: 14px;
            min-height: 165px;
        }}
        .info-card h3, .info-card h4 {{
            color: #0F3D3E !important;
            margin-bottom: 10px !important;
            text-shadow: none !important;
        }}
        .info-card p {{
            color: #1F2937 !important;
            font-size: 0.96rem !important;
            line-height: 1.55 !important;
        }}

        .request-card {{
            background: rgba(255, 255, 255, 0.95) !important;
            border-radius: 16px;
            padding: 20px 24px;
            border: 1px solid #F3E5DF;
            border-left: 6px solid #E76F51;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.08);
            margin-bottom: 14px;
        }}
        .request-card h3 {{
            color: #0F3D3E !important;
            text-shadow: none !important;
        }}
        .request-card p {{
            color: #1F2937 !important;
            font-size: 0.96rem !important;
        }}

        /* Form Containers on Main Page */
        [data-testid="stForm"] {{
            background: rgba(255, 255, 255, 0.94) !important;
            border-radius: 16px !important;
            padding: 22px !important;
            border: 1px solid #D1E2E2 !important;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.07) !important;
        }}

        /* Status Pill Badges */
        .badge {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.82rem;
            font-weight: 700;
        }}
        .badge-available, .badge-approved {{
            background-color: #D8F3DC !important;
            color: #1B4332 !important;
        }}
        .badge-pending {{
            background-color: #FEF3C7 !important;
            color: #92400E !important;
        }}
        .badge-rejected {{
            background-color: #FEE2E2 !important;
            color: #991B1B !important;
        }}
        .badge-collected {{
            background-color: #DBEAFE !important;
            color: #1E40AF !important;
        }}

        /* Primary Buttons (Bright White Text) */
        .stButton > button,
        .stFormSubmitButton > button {{
            background-color: #0F3D3E !important;
            color: #FFFFFF !important;
            font-family: 'Poppins', sans-serif !important;
            font-weight: 600 !important;
            border-radius: 10px !important;
            border: none !important;
            padding: 0.55rem 1.2rem !important;
        }}
        .stButton > button p,
        .stButton > button span,
        .stFormSubmitButton > button p,
        .stFormSubmitButton > button span {{
            color: #FFFFFF !important;
        }}
        .stButton > button:hover,
        .stFormSubmitButton > button:hover {{
            background-color: #E76F51 !important;
        }}
         /* Chart Card Background */
        [data-testid="stVegaLiteChart"] {{
            background: rgba(255, 255, 255, 0.95) !important;
            padding: 16px !important;
            border-radius: 16px !important;
            border: 1px solid #D1E2E2 !important;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.08) !important;
        }}
         /* Prevent old page content from ghosting during page switches */
         
        [data-testid="stAppViewBlockContainer"] * {{
            transition: none !important;
        }}
    </style>
    """, unsafe_allow_html=True)

# Helper function to display API responses
def get_message(response):
    try:
        result = response.json()

        if response.status_code >= 400:
            return False, result.get("detail", result)

        if isinstance(result, dict):
            message = result.get("message")
            status = result.get("status")

            if status == "error":
                return False, message or "An error occurred"

            if message:
                return True, message

        return True, result

    except requests.exceptions.JSONDecodeError:
        return False, "Invalid response from server"

# Sidebar Navigation
st.sidebar.title("🍲 FoodBridge")
st.sidebar.write("Share Food. Reduce Waste. Help People.")
st.sidebar.divider()

menu = st.sidebar.selectbox(
    "Select Operation",
    [
        "📊 Dashboard",
        "🍱 Donate Food",
        "🔍 Find Food",
        "📋 Manage Requests"
    ]
)
# Apply route-specific background image (70% transparent overlay)
set_bg_image(ROUTE_IMAGES.get(menu, ""))

# --------------------------------------------------
# 1. DASHBOARD
# --------------------------------------------------

if menu == "📊 Dashboard":

    st.title("📊 FoodBridge Impact Dashboard")
    st.write("Live overview of community food donations and NGO requests.")

    try:
        response = requests.get(
            f"{API_URL}/dashboard",
            timeout=10
        )

        response.raise_for_status()
        data = response.json()

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">🍱 Total Donations</div>
                <div class="metric-value">{data.get("total_donations", 0)}</div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">✅ Available Now</div>
                <div class="metric-value">{data.get("available_donations", 0)}</div>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown(f"""
            <div class="metric-card accent">
                <div class="metric-title">📩 Total Requests</div>
                <div class="metric-value">{data.get("total_requests", 0)}</div>
            </div>
            """, unsafe_allow_html=True)

        with col4:
            st.markdown(f"""
            <div class="metric-card accent">
                <div class="metric-title">🤝 Approved / Collected</div>
                <div class="metric-value">{data.get("approved_requests", 0)}</div>
            </div>
            """, unsafe_allow_html=True)

        # Visual Story Cards on Main Page
        st.subheader("🌟 How FoodBridge Works")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("""
            <div class="info-card">
                <h4>1. Restaurants Share Surplus</h4>
                <p>Post fresh, extra meals before the pickup deadline instead of letting good food go to waste.</p>
            </div>
            """, unsafe_allow_html=True)
        with c2:
            st.markdown("""
            <div class="info-card">
                <h4>2. NGOs Request Meals</h4>
                <p>Local shelters and charities browse live availability and request the exact meal count needed.</p>
            </div>
            """, unsafe_allow_html=True)
        with c3:
            st.markdown("""
            <div class="info-card">
                <h4>3. Fast Pickup & Delivery</h4>
                <p>Requests are approved in real time and tracked from pickup to community distribution.</p>
            </div>
            """, unsafe_allow_html=True)

                # --------------------------------------------------
        # LIVE DATA ANALYSIS & CHARTS
        # --------------------------------------------------
        st.divider()
        st.subheader("📈 Live Food & Request Analytics")

        food_resp = requests.get(f"{API_URL}/food", timeout=10)
        req_resp = requests.get(f"{API_URL}/requests", timeout=10)

        food_items_data = food_resp.json() if food_resp.status_code == 200 else {}
        req_items_data = req_resp.json() if req_resp.status_code == 200 else {}

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            st.markdown("""
            <div class="info-card" style="min-height: auto; padding-bottom: 12px;">
                <h4>🍲 Available Servings by Food Item</h4>
                <p>Current stock remaining across donated meals.</p>
            </div>
            """, unsafe_allow_html=True)

            if food_items_data:
                food_chart_data = {}
                for item in food_items_data.values():
                    name = item.get("food_name", "Unknown")
                    qty = item.get("quantity", 0)
                    food_chart_data[name] = food_chart_data.get(name, 0) + qty

                st.bar_chart(food_chart_data, color="#0F3D3E")
            else:
                st.info("No food donation data available for chart.")

        with chart_col2:
            st.markdown("""
            <div class="info-card" style="min-height: auto; padding-bottom: 12px;">
                <h4>📋 NGO Requests by Status</h4>
                <p>Breakdown of Pending, Approved, Collected, and Rejected requests.</p>
            </div>
            """, unsafe_allow_html=True)

            if req_items_data:
                status_counts = {
                    "Pending": 0,
                    "Approved": 0,
                    "Collected": 0,
                    "Rejected": 0
                }
                for req in req_items_data.values():
                    status = req.get("status", "Pending")
                    if status in status_counts:
                        status_counts[status] += 1

                st.bar_chart(status_counts, color="#E76F51")
            else:
                st.info("No request data available for chart.")

    except requests.exceptions.RequestException as e:
        st.error(f"Backend connection error: {e}")

# --------------------------------------------------
# 2. DONATE FOOD
# --------------------------------------------------

elif menu == "🍱 Donate Food":

    st.title("🍱 Donate Surplus Food")
    st.write("Share your extra meals with local NGOs and shelters.")

    with st.form("donate_food_form"):

        col1, col2 = st.columns(2)
        with col1:
            donor_name = st.text_input("Donor / Restaurant Name")
            food_name = st.text_input("Food Item Name")
            quantity = st.number_input(
                "Quantity (Servings / Packets)",
                min_value=1,
                step=1
            )

        with col2:
            location = st.text_input("Pickup Location / Area")
            pickup_date = st.date_input(
                "Pickup Date",
                value=date.today()
            )
            pickup_time = st.time_input(
                "Pickup Time",
                value=time(18, 0)
            )

        notes = st.text_area("Additional Information (e.g., Vegetarian, Allergens, Packaging)")

        submit = st.form_submit_button("Publish Food Donation")

        if submit:

            if not donor_name or not food_name or not location:
                st.warning("Please fill in all required fields.")

            else:

                pickup_deadline = datetime.combine(
                    pickup_date,
                    pickup_time
                ).strftime("%Y-%m-%d %H:%M")

                payload = {
                    "donor_name": donor_name,
                    "food_name": food_name,
                    "quantity": quantity,
                    "location": location,
                    "pickup_deadline": pickup_deadline,
                    "notes": notes
                }

                try:
                    response = requests.post(
                        f"{API_URL}/food",
                        params=payload,
                        timeout=10
                    )

                    success, result = get_message(response)

                    if success:
                        st.success(result)
                    else:
                        st.error(result)

                except requests.exceptions.RequestException as e:
                    st.error(f"Backend connection error: {e}")
# --------------------------------------------------
# 3. FIND FOOD
# --------------------------------------------------

elif menu == "🔍 Find Food":

    st.title("🔍 Find Available Food")
    st.write("Browse live food donations and submit a pickup request for your organization.")

    try:
        response = requests.get(
            f"{API_URL}/food",
            timeout=10
        )

        response.raise_for_status()
        food_data = response.json()

        if not food_data:
            st.info("No food donations available.")

        else:

            # Search & Sort Controls
            filter_col1, filter_col2 = st.columns([2, 1])
            with filter_col1:
                search_query = st.text_input(
                    "🔎 Search by Food Name, Donor, or Location",
                    placeholder="e.g. Kukatpally, Biryani, Rice..."
                ).strip().lower()

            with filter_col2:
                sort_option = st.selectbox(
                    "Sort By",
                    [
                        "Earliest Pickup Deadline",
                        "Highest Quantity First",
                        "Lowest Quantity First"
                    ]
                )

            # Filter available food items matching search query
            filtered_items = []
            for food_id, food in food_data.items():
                if food.get("status") == "Available":
                    searchable_text = (
                        f"{food.get('food_name', '')} "
                        f"{food.get('location', '')} "
                        f"{food.get('donor_name', '')} "
                        f"{food.get('notes', '')}"
                    ).lower()

                    if not search_query or search_query in searchable_text:
                        filtered_items.append((food_id, food))

            # Sort filtered items
            if sort_option == "Earliest Pickup Deadline":
                filtered_items.sort(key=lambda x: x[1].get("pickup_deadline", ""))
            elif sort_option == "Highest Quantity First":
                filtered_items.sort(key=lambda x: int(x[1].get("quantity", 0)), reverse=True)
            elif sort_option == "Lowest Quantity First":
                filtered_items.sort(key=lambda x: int(x[1].get("quantity", 0)))

            if not filtered_items:
                st.info("No matching available food donations found.")

            for food_id, food in filtered_items:

                # Styled Card Holder for each Food Donation
                st.markdown(f"""
                <div class="info-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <h3 style="margin: 0;">🍲 {food.get('food_name', 'Unnamed Food')}</h3>
                        <span class="badge badge-available">● Available ({food.get('quantity', 0)} left)</span>
                    </div>
                    <p style="margin-top: 10px; margin-bottom: 4px;">
                        <strong>Donor:</strong> {food.get('donor_name', 'Unknown')} &nbsp;|&nbsp;
                        <strong>Location:</strong> {food.get('location', 'N/A')}
                    </p>
                    <p style="margin-bottom: 4px;">
                        <strong>Pickup Deadline:</strong> {food.get('pickup_deadline', 'N/A')}
                    </p>
                    <p style="margin-bottom: 0; color: #4B5563;">
                        <strong>Notes:</strong> {food.get('notes', 'None')}
                    </p>
                </div>
                """, unsafe_allow_html=True)

                with st.form(f"request_form_{food_id}"):

                    st.write("**Request This Donation**")

                    c1, c2, c3 = st.columns(3)
                    with c1:
                        organization_name = st.text_input(
                            "NGO / Organization Name",
                            key=f"org_{food_id}"
                        )
                    with c2:
                        contact = st.text_input(
                            "Contact Number",
                            key=f"contact_{food_id}"
                        )
                    with c3:
                        requested_quantity = st.number_input(
                            "Quantity",
                            min_value=1,
                            max_value=int(food.get("quantity", 1)),
                            step=1,
                            key=f"quantity_{food_id}"
                        )

                    request_submit = st.form_submit_button("Submit Request")

                    if request_submit:

                        if not organization_name or not contact:
                            st.warning("Please enter organization name and contact.")

                        else:

                            payload = {
                                "organization_name": organization_name,
                                "contact": contact,
                                "requested_quantity": requested_quantity
                            }

                            try:
                                response = requests.post(
                                    f"{API_URL}/food/{food_id}/request",
                                    params=payload,
                                    timeout=10
                                )

                                success, result = get_message(response)

                                if success:
                                    st.success(result)
                                else:
                                    st.error(result)

                            except requests.exceptions.RequestException as e:
                                st.error(f"Backend connection error: {e}")

                st.write("")
    except requests.exceptions.RequestException as e:
        st.error(f"Backend connection error: {e}")
        


# --------------------------------------------------
# 4. MANAGE REQUESTS
# --------------------------------------------------

elif menu == "📋 Manage Requests":

    st.title("📋 Manage Food Requests")
    st.write("Review NGO requests, approve pickups, and track collected donations.")

    try:
        response = requests.get(
            f"{API_URL}/requests",
            timeout=10
        )

        response.raise_for_status()
        requests_data = response.json()

        if not requests_data:
            st.info("No food requests received yet.")

        else:

            rows = []
            for request_id, request in requests_data.items():
                rows.append({
                    "Request ID": request_id,
                    "Food ID": request.get("food_id"),
                    "Food Name": request.get("food_name"),
                    "Organization": request.get("organization_name"),
                    "Contact": request.get("contact"),
                    "Quantity": request.get("requested_quantity"),
                    "Status": request.get("status")
                })

            st.subheader("All Food Requests Summary")
            st.dataframe(rows, use_container_width=True)

            st.divider()

            for request_id, request in requests_data.items():

                status_text = request.get("status", "Pending")
                badge_class = f"badge-{status_text.lower()}"

                # Styled Card Holder for each Request
                st.markdown(f"""
                <div class="request-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <h3 style="margin: 0;">Request #{request_id} — {request.get('food_name', 'Food')}</h3>
                        <span class="badge {badge_class}">{status_text}</span>
                    </div>
                    <p style="margin-top: 10px; margin-bottom: 0;">
                        <strong>Organization:</strong> {request.get('organization_name', 'Unknown')} &nbsp;|&nbsp;
                        <strong>Contact:</strong> {request.get('contact', 'N/A')} &nbsp;|&nbsp;
                        <strong>Requested Quantity:</strong> {request.get('requested_quantity', 0)}
                    </p>
                </div>
                """, unsafe_allow_html=True)

                # Approve or Reject pending requests
                if status_text == "Pending":

                    col1, col2, _ = st.columns([1, 1, 4])

                    with col1:
                        if st.button("Approve", key=f"approve_{request_id}"):
                            try:
                                response = requests.put(
                                    f"{API_URL}/requests/{request_id}",
                                    params={"status": "Approved"},
                                    timeout=10
                                )
                                success, result = get_message(response)
                                if success:
                                    st.success(result)
                                    st.rerun()
                                else:
                                    st.error(result)
                            except requests.exceptions.RequestException as e:
                                st.error(f"Backend connection error: {e}")

                    with col2:
                        if st.button("Reject", key=f"reject_{request_id}"):
                            try:
                                response = requests.put(
                                    f"{API_URL}/requests/{request_id}",
                                    params={"status": "Rejected"},
                                    timeout=10
                                )
                                success, result = get_message(response)
                                if success:
                                    st.success(result)
                                    st.rerun()
                                else:
                                    st.error(result)
                            except requests.exceptions.RequestException as e:
                                st.error(f"Backend connection error: {e}")

                # Mark approved requests as collected
                elif status_text == "Approved":

                    if st.button("Mark as Collected", key=f"collect_{request_id}"):
                        try:
                            response = requests.put(
                                f"{API_URL}/requests/{request_id}/collect",
                                timeout=10
                            )
                            success, result = get_message(response)
                            if success:
                                st.success(result)
                                st.rerun()
                            else:
                                st.error(result)
                        except requests.exceptions.RequestException as e:
                            st.error(f"Backend connection error: {e}")

                st.write("")

    except requests.exceptions.RequestException as e:
        st.error(f"Backend connection error: {e}")

