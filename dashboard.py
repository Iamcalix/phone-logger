# import streamlit as st
# import pandas as pd
# import gspread
# from google.oauth2.service_account import Credentials
# import plotly.express as px
# import plotly.graph_objects as go
# from datetime import datetime, timedelta
# import hashlib
# import numpy as np

# # Google Sheets setup
# CREDS_FILE = 'credentials.json'
# SHEET_ID = '1lLE2Tt9_4pnnjJIC0GDuaqYP7XV2jB9jJZwIaqq7EXE'

# def connect_google_sheets():
#     """Connect to Google Sheets"""
#     scopes = ["https://www.googleapis.com/auth/spreadsheets"]
#     creds = Credentials.from_service_account_file(CREDS_FILE, scopes=scopes)
#     client = gspread.authorize(creds)
#     sheet = client.open_by_key(SHEET_ID)
#     return sheet

# def clean_column_name(col_name):
#     """Clean column names by removing quotes and special characters"""
#     if isinstance(col_name, str):
#         # Remove quotes and special characters
#         col_name = col_name.replace('"', '').replace("'", "").strip()
#         # Replace spaces with underscores and make lowercase
#         col_name = col_name.lower().replace(' ', '_')
#         # Remove any remaining special characters
#         col_name = ''.join(c for c in col_name if c.isalnum() or c == '_')
#     return col_name

# def is_accepted_comment(comment):
#     """Check if comment indicates acceptance (handles emoji format)"""
#     if pd.isna(comment) or comment == '':
#         return False
    
#     comment_str = str(comment).lower()
    
#     # Check for various accepted formats
#     if '✅' in comment_str and 'accepted' in comment_str:
#         return True
#     elif 'accepted' in comment_str:
#         return True
#     elif '✓' in comment_str and 'accepted' in comment_str:
#         return True
    
#     return False

# def is_done_remark(remark):
#     """Check if setting officer remark indicates completion"""
#     if pd.isna(remark) or remark == '':
#         return False
    
#     remark_str = str(remark).lower().strip()
#     return remark_str == 'done'

# def load_and_deduplicate_sheet1():
#     """Load and deduplicate Sheet1 data with manual header handling"""
#     try:
#         sheet = connect_google_sheets()
#         worksheet = sheet.worksheet('Sheet1')
        
#         # Get all values without automatic header processing
#         all_values = worksheet.get_all_values()
        
#         if len(all_values) < 1:
#             return pd.DataFrame()
        
#         # Manually process headers to handle duplicates
#         raw_headers = all_values[0]
        
#         # Clean and make headers unique
#         cleaned_headers = []
#         header_count = {}
        
#         for header in raw_headers:
#             clean_header = clean_column_name(header)
#             if clean_header == '':
#                 clean_header = 'unnamed_column'
            
#             # Handle duplicate headers
#             if clean_header in header_count:
#                 header_count[clean_header] += 1
#                 clean_header = f"{clean_header}_{header_count[clean_header]}"
#             else:
#                 header_count[clean_header] = 1
            
#             cleaned_headers.append(clean_header)
        
#         # Create DataFrame with manual headers
#         if len(all_values) > 1:
#             data_rows = all_values[1:]
#             df = pd.DataFrame(data_rows, columns=cleaned_headers)
#         else:
#             df = pd.DataFrame(columns=cleaned_headers)
        
#         # Create unique IDs
#         df['unique_id'] = df.apply(lambda row: create_unique_id(row, 'sheet1'), axis=1)
        
#         # Remove duplicates based on unique_id
#         df = df.drop_duplicates(subset=['unique_id'], keep='last')
        
#         # Convert timestamp if column exists
#         timestamp_col = None
#         for col in df.columns:
#             if 'timestamp' in col or 'time' in col:
#                 timestamp_col = col
#                 break
        
#         if timestamp_col:
#             df[timestamp_col] = pd.to_datetime(df[timestamp_col], errors='coerce')
            
#         st.success(f"Loaded {len(df)} unique records from Sheet1")
#         return df
        
#     except Exception as e:
#         st.error(f"Error loading Sheet1 data: {e}")
#         return pd.DataFrame()

# def load_and_deduplicate_sheet2():
#     """Load and deduplicate AcceptedData sheet with manual header handling"""
#     try:
#         sheet = connect_google_sheets()
#         worksheet = sheet.worksheet('AcceptedData')
        
#         # Get all values without automatic header processing
#         all_values = worksheet.get_all_values()
        
#         if len(all_values) < 1:
#             return pd.DataFrame()
        
#         # Manually process headers to handle duplicates
#         raw_headers = all_values[0]
        
#         # Clean and make headers unique
#         cleaned_headers = []
#         header_count = {}
        
#         for header in raw_headers:
#             clean_header = clean_column_name(header)
#             if clean_header == '':
#                 clean_header = 'unnamed_column'
            
#             # Handle duplicate headers
#             if clean_header in header_count:
#                 header_count[clean_header] += 1
#                 clean_header = f"{clean_header}_{header_count[clean_header]}"
#             else:
#                 header_count[clean_header] = 1
            
#             cleaned_headers.append(clean_header)
        
#         # Create DataFrame with manual headers
#         if len(all_values) > 1:
#             data_rows = all_values[1:]
#             df = pd.DataFrame(data_rows, columns=cleaned_headers)
#         else:
#             df = pd.DataFrame(columns=cleaned_headers)
        
#         # Create unique IDs
#         df['unique_id'] = df.apply(lambda row: create_unique_id(row, 'sheet2'), axis=1)
        
#         # Remove duplicates based on unique_id
#         df = df.drop_duplicates(subset=['unique_id'], keep='last')
        
#         # Convert timestamp if column exists
#         timestamp_col = None
#         for col in df.columns:
#             if 'timestamp' in col or 'time' in col:
#                 timestamp_col = col
#                 break
        
#         if timestamp_col:
#             df[timestamp_col] = pd.to_datetime(df[timestamp_col], errors='coerce')
            
#         st.success(f"Loaded {len(df)} unique records from AcceptedData")
#         return df
        
#     except Exception as e:
#         st.error(f"Error loading AcceptedData: {e}")
#         return pd.DataFrame()

# def create_unique_id(row, sheet_source):
#     """Create a unique identifier for each row to detect duplicates"""
#     # Try to find key columns with flexible naming
#     phone_col = None
#     customer_col = None
#     timestamp_col = None
    
#     for col in row.index:
#         if 'phone' in col:
#             phone_col = col
#         elif 'customer' in col or 'details' in col:
#             customer_col = col
#         elif 'timestamp' in col or 'time' in col:
#             timestamp_col = col
    
#     # Get values with fallbacks
#     phone_val = str(row[phone_col]) if phone_col and phone_col in row else ''
#     customer_val = str(row[customer_col]) if customer_col and customer_col in row else ''
#     timestamp_val = str(row[timestamp_col]) if timestamp_col and timestamp_col in row else ''
    
#     unique_string = f"{phone_val}_{customer_val}_{timestamp_val}_{sheet_source}"
#     return hashlib.md5(unique_string.encode()).hexdigest()

# def detect_cross_sheet_duplicates(df_sheet1, df_sheet2):
#     """Detect and report duplicates between sheets"""
#     if df_sheet1.empty or df_sheet2.empty:
#         return set()
    
#     sheet1_ids = set(df_sheet1['unique_id']) if 'unique_id' in df_sheet1.columns else set()
#     sheet2_ids = set(df_sheet2['unique_id']) if 'unique_id' in df_sheet2.columns else set()
    
#     cross_duplicates = sheet1_ids.intersection(sheet2_ids)
    
#     if cross_duplicates:
#         st.warning(f"Found {len(cross_duplicates)} potential cross-sheet duplicates")
        
#         # Show duplicate details
#         with st.expander("View Cross-Sheet Duplicates"):
#             dup_sheet1 = df_sheet1[df_sheet1['unique_id'].isin(cross_duplicates)]
#             dup_sheet2 = df_sheet2[df_sheet2['unique_id'].isin(cross_duplicates)]
            
#             st.write("Sheet1 duplicates:")
#             # Show available columns
#             display_cols1 = [col for col in ['phone', 'customers_details', 'timestamp'] if col in dup_sheet1.columns]
#             if display_cols1:
#                 st.dataframe(dup_sheet1[display_cols1].head())
            
#             st.write("Sheet2 duplicates:")
#             display_cols2 = [col for col in ['phone', 'customers_details', 'timestamp'] if col in dup_sheet2.columns]
#             if display_cols2:
#                 st.dataframe(dup_sheet2[display_cols2].head())
    
#     return cross_duplicates

# def find_column_by_pattern(df, patterns):
#     """Find column names that match given patterns"""
#     for pattern in patterns:
#         for col in df.columns:
#             if any(p in col.lower() for p in pattern):
#                 return col
#     return None

# def calculate_customer_care_daily_analysis(df_sheet1):
#     """Calculate daily analysis for customer care team"""
#     if df_sheet1.empty:
#         return {}, pd.DataFrame(), {}
    
#     # Find relevant columns
#     timestamp_col = find_column_by_pattern(df_sheet1, [['timestamp', 'time', 'date']])
#     comments_col = find_column_by_pattern(df_sheet1, [['comment', 'status', 'action']])
#     officer_col = find_column_by_pattern(df_sheet1, [['officer', 'agent', 'executive']])
    
#     if not timestamp_col or not comments_col:
#         return {}, pd.DataFrame(), {}
    
#     # Ensure timestamp is datetime
#     df_sheet1[timestamp_col] = pd.to_datetime(df_sheet1[timestamp_col], errors='coerce')
    
#     # Extract date from timestamp
#     df_sheet1['date'] = df_sheet1[timestamp_col].dt.date
    
#     # Daily analysis - total customers and acceptance rate
#     daily_stats = df_sheet1.groupby('date').agg({
#         comments_col: 'count',
#         'unique_id': 'count'
#     }).rename(columns={comments_col: 'total_customers', 'unique_id': 'total_records'})
    
#     # Calculate accepted customers per day
#     accepted_mask = df_sheet1[comments_col].apply(is_accepted_comment)
#     accepted_daily = df_sheet1[accepted_mask].groupby('date').size()
#     daily_stats['accepted_customers'] = accepted_daily
#     daily_stats['accepted_customers'] = daily_stats['accepted_customers'].fillna(0)
    
#     # Calculate acceptance rate per day
#     daily_stats['acceptance_rate'] = (daily_stats['accepted_customers'] / daily_stats['total_customers'] * 100).round(2)
    
#     # Officer performance analysis
#     officer_performance = {}
#     if officer_col:
#         # Overall officer performance
#         officer_stats = df_sheet1[accepted_mask].groupby(officer_col).agg({
#             'unique_id': 'count',
#             comments_col: 'count'
#         }).rename(columns={'unique_id': 'accepted_customers', comments_col: 'total_processed'})
        
#         # Calculate officer daily performance
#         officer_daily = df_sheet1[accepted_mask].groupby([officer_col, 'date']).size().reset_index()
#         officer_daily.columns = [officer_col, 'date', 'accepted_count']
        
#         # Calculate daily performance per officer
#         officer_daily_performance = df_sheet1.groupby(['date', officer_col]).apply(
#             lambda x: pd.Series({
#                 'total_customers': len(x),
#                 'accepted_customers': x[comments_col].apply(is_accepted_comment).sum(),
#                 'acceptance_rate': (x[comments_col].apply(is_accepted_comment).sum() / len(x) * 100) if len(x) > 0 else 0
#             })
#         ).reset_index()
        
#         officer_performance = {
#             'overall': officer_stats,
#             'daily': officer_daily,
#             'daily_detailed': officer_daily_performance
#         }
    
#     return daily_stats.to_dict('index'), daily_stats, officer_performance

# def calculate_setting_officer_daily_analysis(df_sheet2):
#     """Calculate daily analysis for setting officers from AcceptedData sheet"""
#     if df_sheet2.empty:
#         return {}, pd.DataFrame(), {}
    
#     # Find relevant columns in AcceptedData sheet - using exact column names
#     timestamp_col = find_column_by_pattern(df_sheet2, [['timestamp', 'time', 'date']])
#     setting_officer_col = find_column_by_pattern(df_sheet2, [['setting_officer']])  # Exact match for setting officer
#     setting_remarks_col = find_column_by_pattern(df_sheet2, [['setting_officer_remarks']])  # Exact match for remarks
    
#     if not timestamp_col:
#         st.error("❌ Timestamp column not found in AcceptedData sheet")
#         return {}, pd.DataFrame(), {}
#     if not setting_officer_col:
#         st.error("❌ 'setting officer' column not found in AcceptedData sheet")
#         return {}, pd.DataFrame(), {}
#     if not setting_remarks_col:
#         st.error("❌ 'setting officer remarks' column not found in AcceptedData sheet")
#         return {}, pd.DataFrame(), {}
    
#     # Ensure timestamp is datetime
#     df_sheet2[timestamp_col] = pd.to_datetime(df_sheet2[timestamp_col], errors='coerce')
    
#     # Extract date from timestamp
#     df_sheet2['date'] = df_sheet2[timestamp_col].dt.date
    
#     # Daily analysis for setting officers - count assignments per day
#     daily_stats = df_sheet2.groupby('date').agg({
#         setting_officer_col: 'count',
#         'unique_id': 'count'
#     }).rename(columns={setting_officer_col: 'total_assignments', 'unique_id': 'total_records'})
    
#     # Calculate completed assignments per day (where remarks = 'done')
#     completed_mask = df_sheet2[setting_remarks_col].apply(is_done_remark)
#     completed_daily = df_sheet2[completed_mask].groupby('date').size()
#     daily_stats['completed_assignments'] = completed_daily
#     daily_stats['completed_assignments'] = daily_stats['completed_assignments'].fillna(0)
    
#     # Calculate completion rate per day
#     daily_stats['completion_rate'] = (daily_stats['completed_assignments'] / daily_stats['total_assignments'] * 100).round(2)
    
#     # Setting officer performance analysis
#     setting_officer_performance = {}
    
#     # Overall setting officer performance
#     setting_officer_stats = df_sheet2.groupby(setting_officer_col).agg({
#         'unique_id': 'count',
#         setting_remarks_col: 'count'
#     }).rename(columns={'unique_id': 'total_assignments', setting_remarks_col: 'total_records'})
    
#     # Calculate completed assignments per officer
#     completed_by_officer = df_sheet2[completed_mask].groupby(setting_officer_col).size()
#     setting_officer_stats['completed_assignments'] = completed_by_officer
#     setting_officer_stats['completed_assignments'] = setting_officer_stats['completed_assignments'].fillna(0)
    
#     # Calculate completion rate per officer
#     setting_officer_stats['completion_rate'] = (setting_officer_stats['completed_assignments'] / setting_officer_stats['total_assignments'] * 100).round(2)
    
#     # Calculate setting officer daily performance
#     setting_officer_daily = df_sheet2.groupby(['date', setting_officer_col]).apply(
#         lambda x: pd.Series({
#             'total_assignments': len(x),
#             'completed_assignments': x[setting_remarks_col].apply(is_done_remark).sum(),
#             'completion_rate': (x[setting_remarks_col].apply(is_done_remark).sum() / len(x) * 100) if len(x) > 0 else 0
#         })
#     ).reset_index()
    
#     setting_officer_performance = {
#         'overall': setting_officer_stats,
#         'daily_detailed': setting_officer_daily
#     }
    
#     st.success(f"✅ Setting Officers Analysis Complete: {len(daily_stats)} days of data processed")
#     return daily_stats.to_dict('index'), daily_stats, setting_officer_performance

# def calculate_metrics(df_sheet1, df_sheet2, cross_duplicates):
#     """Calculate all metrics for the dashboard with duplicate handling"""
    
#     # Get today's date
#     today = datetime.now().date()
#     yesterday = today - timedelta(days=1)
    
#     # Remove cross-sheet duplicates from calculations
#     if cross_duplicates:
#         df_sheet1_clean = df_sheet1[~df_sheet1['unique_id'].isin(cross_duplicates)]
#         df_sheet2_clean = df_sheet2[~df_sheet2['unique_id'].isin(cross_duplicates)]
#     else:
#         df_sheet1_clean = df_sheet1
#         df_sheet2_clean = df_sheet2
    
#     # Calculate daily analysis for both teams
#     customer_care_daily_dict, customer_care_daily_stats, customer_care_performance = calculate_customer_care_daily_analysis(df_sheet1_clean)
#     setting_officer_daily_dict, setting_officer_daily_stats, setting_officer_performance = calculate_setting_officer_daily_analysis(df_sheet2_clean)
    
#     # Sheet1 Metrics (Customer Care)
#     total_customers = len(df_sheet1_clean)
    
#     # Find comments column with flexible naming
#     comments_col = find_column_by_pattern(df_sheet1_clean, [['comment', 'status', 'action']])
    
#     # Acceptance rate from Sheet1 using the new function
#     acceptance_rate = 0
#     acceptance_count = 0
#     if comments_col and comments_col in df_sheet1_clean.columns:
#         accepted_mask = df_sheet1_clean[comments_col].apply(is_accepted_comment)
#         acceptance_count = accepted_mask.sum()
#         acceptance_rate = (acceptance_count / total_customers * 100) if total_customers > 0 else 0
    
#     # Pending reviews (Accepted but not processed in Sheet2)
#     pending_reviews = 0
#     if comments_col and comments_col in df_sheet1_clean.columns:
#         accepted_customers = df_sheet1_clean[df_sheet1_clean[comments_col].apply(is_accepted_comment)]
        
#         # Get unique identifiers for comparison
#         accepted_ids = set(accepted_customers['unique_id']) if 'unique_id' in accepted_customers.columns else set()
#         sheet2_ids = set(df_sheet2_clean['unique_id']) if 'unique_id' in df_sheet2_clean.columns else set()
        
#         pending_reviews = len(accepted_ids - sheet2_ids)
    
#     # Today's activity (unique entries from today)
#     today_activity = 0
#     timestamp_col = find_column_by_pattern(df_sheet1_clean, [['timestamp', 'time', 'date']])
#     if timestamp_col and timestamp_col in df_sheet1_clean.columns:
#         today_activity = len(df_sheet1_clean[pd.to_datetime(df_sheet1_clean[timestamp_col], errors='coerce').dt.date == today])
#     else:
#         today_activity = len(df_sheet1_clean)
    
#     # Status distribution (using cleaned data)
#     status_distribution = {'Accepted': 0, 'Hapokel': 0, 'Contacted': 0}
#     if comments_col and comments_col in df_sheet1_clean.columns:
#         # Count different status types
#         status_counts = {}
#         total = len(df_sheet1_clean)
        
#         # Count accepted (using our function)
#         accepted_count = df_sheet1_clean[comments_col].apply(is_accepted_comment).sum()
#         status_counts['Accepted'] = accepted_count
        
#         # Count other statuses
#         for comment in df_sheet1_clean[comments_col]:
#             comment_str = str(comment).lower()
#             if 'hapokel' in comment_str:
#                 status_counts['Hapokel'] = status_counts.get('Hapokel', 0) + 1
#             elif 'contacted' in comment_str:
#                 status_counts['Contacted'] = status_counts.get('Contacted', 0) + 1
        
#         # Calculate percentages
#         for status in ['Accepted', 'Hapokel', 'Contacted']:
#             status_distribution[status] = (status_counts.get(status, 0) / total * 100) if total > 0 else 0
    
#     # iPhone models distribution (using cleaned data)
#     model_col = find_column_by_pattern(df_sheet1_clean, [['model', 'iphone', 'i_model']])
#     if model_col and model_col in df_sheet1_clean.columns:
#         iphone_models = df_sheet1_clean[model_col].value_counts().head(3)
#     else:
#         iphone_models = pd.Series()
    
#     # Officer performance (from cleaned Sheet1)
#     officer_col = find_column_by_pattern(df_sheet1_clean, [['officer', 'agent', 'executive']])
#     if officer_col and officer_col in df_sheet1_clean.columns and comments_col:
#         accepted_mask = df_sheet1_clean[comments_col].apply(is_accepted_comment)
#         officer_perf_data = df_sheet1_clean[accepted_mask][officer_col].value_counts()
#     else:
#         officer_perf_data = pd.Series()
    
#     # Setting officer performance (from cleaned Sheet2)
#     setting_remarks_col = find_column_by_pattern(df_sheet2_clean, [['setting_officer_remarks']])
#     setting_officer_col = find_column_by_pattern(df_sheet2_clean, [['setting_officer']])
    
#     if setting_remarks_col and setting_remarks_col in df_sheet2_clean.columns and setting_officer_col:
#         completed_mask = df_sheet2_clean[setting_remarks_col].apply(is_done_remark)
#         setting_officer_perf_data = df_sheet2_clean[completed_mask][setting_officer_col].value_counts()
#     else:
#         setting_officer_perf_data = pd.Series()
    
#     return {
#         'total_customers': total_customers,
#         'acceptance_rate': acceptance_rate,
#         'pending_reviews': pending_reviews,
#         'today_activity': today_activity,
#         'status_distribution': status_distribution,
#         'iphone_models': iphone_models,
#         'officer_performance': officer_perf_data,
#         'setting_officer_performance': setting_officer_perf_data,
#         'duplicate_count': len(cross_duplicates),
#         'sheet1_clean_count': len(df_sheet1_clean),
#         'sheet2_clean_count': len(df_sheet2_clean),
#         'customer_care_daily': customer_care_daily_stats,
#         'setting_officer_daily': setting_officer_daily_stats,
#         'customer_care_detailed': customer_care_performance,
#         'setting_officer_detailed': setting_officer_performance
#     }

# def create_dashboard():
#     st.set_page_config(page_title="iPhone CRM Dashboard", layout="wide")
    
#     # Custom CSS to match the design
#     st.markdown("""
#     <style>
#     .metric-card {
#         background-color: #f0f2f6;
#         padding: 20px;
#         border-radius: 10px;
#         margin: 10px 0;
#     }
#     .metric-value {
#         font-size: 24px;
#         font-weight: bold;
#         color: #1f77b4;
#     }
#     .metric-change {
#         font-size: 14px;
#         font-weight: normal;
#     }
#     .up { color: #00ff00; }
#     .down { color: #ff0000; }
#     .duplicate-warning {
#         background-color: #fff3cd;
#         border: 1px solid #ffeaa7;
#         border-radius: 5px;
#         padding: 10px;
#         margin: 10px 0;
#     }
#     </style>
#     """, unsafe_allow_html=True)
    
#     # Header
#     st.title("iPhone CRM Dashboard")
#     st.subheader("Real-time analytics and insights")
    
#     # Load and deduplicate data
#     with st.spinner("Loading and deduplicating data..."):
#         df_sheet1 = load_and_deduplicate_sheet1()
#         df_sheet2 = load_and_deduplicate_sheet2()
    
#     if df_sheet1.empty:
#         st.warning("No data found in Sheet1. Please check your Google Sheets configuration.")
#         return
    
#     # Detect cross-sheet duplicates
#     cross_duplicates = detect_cross_sheet_duplicates(df_sheet1, df_sheet2)
    
#     # Calculate metrics with duplicate handling
#     metrics = calculate_metrics(df_sheet1, df_sheet2, cross_duplicates)
    
#     # Show duplicate summary
#     if metrics['duplicate_count'] > 0:
#         st.markdown(f"""
#         <div class="duplicate-warning">
#             ⚠️ Found {metrics['duplicate_count']} cross-sheet duplicates. These have been excluded from calculations.
#             Clean records: Sheet1 ({metrics['sheet1_clean_count']}), Sheet2 ({metrics['sheet2_clean_count']})
#         </div>
#         """, unsafe_allow_html=True)
    
#     # Main metrics row
#     col1, col2, col3, col4 = st.columns(4)
    
#     with col1:
#         st.markdown(f"""
#         <div class="metric-card">
#             <div>Total Customers</div>
#             <div class="metric-value">{metrics['total_customers']}</div>
#             <div class="metric-change up">↑ 12% from yesterday</div>
#         </div>
#         """, unsafe_allow_html=True)
    
#     with col2:
#         st.markdown(f"""
#         <div class="metric-card">
#             <div>Acceptance Rate</div>
#             <div class="metric-value">{metrics['acceptance_rate']:.1f}%</div>
#             <div class="metric-change up">↑ 5% from yesterday</div>
#         </div>
#         """, unsafe_allow_html=True)
    
#     with col3:
#         st.markdown(f"""
#         <div class="metric-card">
#             <div>Pending Reviews</div>
#             <div class="metric-value">{metrics['pending_reviews']}</div>
#             <div class="metric-change down">↓ 8% from yesterday</div>
#         </div>
#         """, unsafe_allow_html=True)
    
#     with col4:
#         st.markdown(f"""
#         <div class="metric-card">
#             <div>Today's Activity</div>
#             <div class="metric-value">{metrics['today_activity']}</div>
#             <div class="metric-change up">↑ 15% from yesterday</div>
#         </div>
#         """, unsafe_allow_html=True)
    
#     # Daily Analysis Section - Customer Care
#     st.markdown("## 📊 Customer Care Daily Performance")
    
#     if not metrics['customer_care_daily'].empty:
#         col9, col10 = st.columns(2)
        
#         with col9:
#             st.markdown("### Daily Acceptance Rate Trend")
            
#             # Line chart for daily acceptance rate
#             fig_daily = px.line(metrics['customer_care_daily'].reset_index(), 
#                                x='date', y='acceptance_rate',
#                                title='Daily Acceptance Rate Trend',
#                                labels={'date': 'Date', 'acceptance_rate': 'Acceptance Rate (%)'})
#             fig_daily.update_layout(height=400)
#             st.plotly_chart(fig_daily, use_container_width=True)
        
#         with col10:
#             st.markdown("### Daily Customer Volume by Officer")
            
#             # Stacked bar chart for daily customer volume by officer
#             if 'daily_detailed' in metrics['customer_care_detailed'] and not metrics['customer_care_detailed']['daily_detailed'].empty:
#                 officer_col = find_column_by_pattern(df_sheet1, [['officer', 'agent', 'executive']])
#                 if officer_col:
#                     # Create a color map for officers
#                     unique_officers = metrics['customer_care_detailed']['daily_detailed'][officer_col].unique()
#                     colors = px.colors.qualitative.Set3
#                     color_map = {officer: colors[i % len(colors)] for i, officer in enumerate(unique_officers)}
                    
#                     fig_volume_stacked = px.bar(
#                         metrics['customer_care_detailed']['daily_detailed'],
#                         x='date',
#                         y='total_customers',
#                         color=officer_col,
#                         title='Daily Customer Volume by Officer',
#                         labels={'date': 'Date', 'total_customers': 'Number of Customers'},
#                         color_discrete_map=color_map
#                     )
#                     fig_volume_stacked.update_layout(height=400, barmode='stack')
#                     st.plotly_chart(fig_volume_stacked, use_container_width=True)
        
#         # Customer Care daily stats table
#         st.markdown("### Customer Care Daily Statistics")
#         display_daily_stats = metrics['customer_care_daily'].reset_index()
#         display_daily_stats['date'] = display_daily_stats['date'].astype(str)
#         st.dataframe(display_daily_stats.style.format({
#             'acceptance_rate': '{:.1f}%',
#             'total_customers': '{:.0f}',
#             'accepted_customers': '{:.0f}'
#         }))
    
#     # Daily Analysis Section - Setting Officers
#     st.markdown("## ⚙️ Setting Officers Daily Performance")
    
#     if not metrics['setting_officer_daily'].empty:
#         col11, col12 = st.columns(2)
        
#         with col11:
#             st.markdown("### Daily Completion Rate Trend")
            
#             # Line chart for daily completion rate
#             fig_completion = px.line(metrics['setting_officer_daily'].reset_index(), 
#                                    x='date', y='completion_rate',
#                                    title='Daily Completion Rate Trend',
#                                    labels={'date': 'Date', 'completion_rate': 'Completion Rate (%)'})
#             fig_completion.update_layout(height=400)
#             st.plotly_chart(fig_completion, use_container_width=True)
        
#         with col12:
#             st.markdown("### Daily Assignments by Setting Officer")
            
#             # Stacked bar chart for daily assignments by setting officer
#             if 'daily_detailed' in metrics['setting_officer_detailed'] and not metrics['setting_officer_detailed']['daily_detailed'].empty:
#                 setting_officer_col = find_column_by_pattern(df_sheet2, [['setting_officer']])
#                 if setting_officer_col:
#                     # Create a color map for setting officers
#                     unique_setting_officers = metrics['setting_officer_detailed']['daily_detailed'][setting_officer_col].unique()
#                     colors = px.colors.qualitative.Pastel
#                     color_map = {officer: colors[i % len(colors)] for i, officer in enumerate(unique_setting_officers)}
                    
#                     fig_assignments_stacked = px.bar(
#                         metrics['setting_officer_detailed']['daily_detailed'],
#                         x='date',
#                         y='total_assignments',
#                         color=setting_officer_col,
#                         title='Daily Assignments by Setting Officer',
#                         labels={'date': 'Date', 'total_assignments': 'Number of Assignments'},
#                         color_discrete_map=color_map
#                     )
#                     fig_assignments_stacked.update_layout(height=400, barmode='stack')
#                     st.plotly_chart(fig_assignments_stacked, use_container_width=True)
        
#         # Setting Officer daily stats table
#         st.markdown("### Setting Officers Daily Statistics")
#         display_setting_stats = metrics['setting_officer_daily'].reset_index()
#         display_setting_stats['date'] = display_setting_stats['date'].astype(str)
#         st.dataframe(display_setting_stats.style.format({
#             'completion_rate': '{:.1f}%',
#             'total_assignments': '{:.0f}',
#             'completed_assignments': '{:.0f}'
#         }))
        
#         # Setting Officer Performance Summary
#         st.markdown("### Setting Officer Performance Summary")
#         if 'overall' in metrics['setting_officer_detailed'] and not metrics['setting_officer_detailed']['overall'].empty:
#             setting_officer_summary = metrics['setting_officer_detailed']['overall'].reset_index()
#             setting_officer_col = find_column_by_pattern(df_sheet2, [['setting_officer']])
#             if setting_officer_col:
#                 setting_officer_summary = setting_officer_summary.rename(columns={setting_officer_col: 'Setting Officer'})
#                 st.dataframe(setting_officer_summary.style.format({
#                     'completion_rate': '{:.1f}%',
#                     'total_assignments': '{:.0f}',
#                     'completed_assignments': '{:.0f}'
#                 }))
#     else:
#         st.info("No setting officer data available in AcceptedData sheet")
#         st.write("Please check if the AcceptedData sheet contains:")
#         st.write("- 'setting officer' column with setting officer names")
#         st.write("- 'setting officer remarks' column with 'Done' comments")
#         st.write("- 'time stamp' column for daily analysis")
    
#     # Second row: Charts and distributions
#     col5, col6 = st.columns(2)
    
#     with col5:
#         st.markdown("### Status Distribution")
        
#         # Status distribution chart
#         status_data = metrics['status_distribution']
#         fig_status = go.Figure(data=[
#             go.Pie(labels=list(status_data.keys()), 
#                   values=list(status_data.values()),
#                   hole=.3)
#         ])
#         fig_status.update_layout(height=300)
#         st.plotly_chart(fig_status, use_container_width=True)
        
#         # Status list
#         st.markdown("""
#         - ✓ Accepted  {:.1f}%
#         - ✗ Hapokel  {:.1f}%
#         - ● Contacted  {:.1f}%
#         """.format(status_data.get('Accepted', 0), 
#                   status_data.get('Hapokel', 0), 
#                   status_data.get('Contacted', 0)))
    
#     with col6:
#         st.markdown("### Popular iPhone Models")
        
#         # iPhone models chart
#         if not metrics['iphone_models'].empty:
#             fig_iphone = px.bar(x=metrics['iphone_models'].index, 
#                                y=metrics['iphone_models'].values,
#                                labels={'x': 'iPhone Model', 'y': 'Count'})
#             fig_iphone.update_layout(height=300)
#             st.plotly_chart(fig_iphone, use_container_width=True)
            
#             # iPhone models list
#             for model, count in metrics['iphone_models'].items():
#                 percentage = (count / metrics['total_customers'] * 100) if metrics['total_customers'] > 0 else 0
#                 st.markdown(f"- {model}  {count} ({percentage:.1f}%)")
#         else:
#             st.info("No iPhone model data available")
    
#     # Third row: Officer Performance
#     st.markdown("### Team Performance Summary")
    
#     col7, col8 = st.columns(2)
    
#     with col7:
#         st.markdown("#### Customer Care Officers")
#         if not metrics['officer_performance'].empty:
#             for officer, count in metrics['officer_performance'].items():
#                 st.markdown(f"- **{officer}**: {count} accepted")
            
#             # Officer performance chart
#             if len(metrics['officer_performance']) > 0:
#                 fig_officer = px.bar(
#                     x=metrics['officer_performance'].index,
#                     y=metrics['officer_performance'].values,
#                     title='Customer Care Officer Performance',
#                     labels={'x': 'Officer', 'y': 'Accepted Customers'}
#                 )
#                 st.plotly_chart(fig_officer, use_container_width=True)
#         else:
#             st.info("No officer performance data available")
    
#     with col8:
#         st.markdown("#### Setting Officers")
#         if not metrics['setting_officer_performance'].empty:
#             for officer, count in metrics['setting_officer_performance'].items():
#                 st.markdown(f"- **{officer}**: {count} completed")
            
#             # Setting officer performance chart
#             if len(metrics['setting_officer_performance']) > 0:
#                 fig_setting_officer = px.bar(
#                     x=metrics['setting_officer_performance'].index,
#                     y=metrics['setting_officer_performance'].values,
#                     title='Setting Officer Performance',
#                     labels={'x': 'Setting Officer', 'y': 'Completed Assignments'}
#                 )
#                 st.plotly_chart(fig_setting_officer, use_container_width=True)
#         else:
#             st.info("No setting officer performance data available")
    
#     # Data preview with duplicate information
#     with st.expander("View Data Details & Duplicates"):
#         tab1, tab2, tab3 = st.tabs(["Clean Customer Care Data", "Clean Accepted Data", "Duplicate Analysis"])
        
#         with tab1:
#             st.write(f"Showing {len(df_sheet1)} records (after deduplication)")
#             st.write("Columns found:", list(df_sheet1.columns))
#             # Show comments column sample to verify emoji handling
#             comments_col = find_column_by_pattern(df_sheet1, [['comment', 'status', 'action']])
#             if comments_col:
#                 st.write(f"Sample comments: {df_sheet1[comments_col].head(10).tolist()}")
#             st.dataframe(df_sheet1.head(20))
        
#         with tab2:
#             st.write(f"Showing {len(df_sheet2)} records (after deduplication)")
#             st.write("Columns found:", list(df_sheet2.columns))
#             # Show setting officer remarks sample
#             setting_remarks_col = find_column_by_pattern(df_sheet2, [['setting_officer_remarks']])
#             if setting_remarks_col:
#                 st.write(f"Sample setting officer remarks: {df_sheet2[setting_remarks_col].head(10).tolist()}")
#             st.dataframe(df_sheet2.head(20))
        
#         with tab3:
#             st.write("Duplicate Analysis")
#             if cross_duplicates:
#                 st.write(f"Total cross-sheet duplicates found: {len(cross_duplicates)}")
#             else:
#                 st.success("No cross-sheet duplicates detected!")

# if __name__ == "__main__":
#     create_dashboard()
import os, json
creds_json = os.getenv("GOOGLE_CREDS")
if creds_json:
    with open("credentials.json", "w") as f:
        f.write(creds_json)
else:
    raise Exception("Missing GOOGLE_CREDS environment variable")
import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import hashlib
import numpy as np
import warnings

# Suppress specific warnings
warnings.filterwarnings('ignore', category=FutureWarning, message='.*DataFrameGroupBy.apply operated on the grouping columns.*')

# Google Sheets setup
CREDS_FILE = 'credentials.json'
SHEET_ID = '1lLE2Tt9_4pnnjJIC0GDuaqYP7XV2jB9jJZwIaqq7EXE'

def connect_google_sheets():
    """Connect to Google Sheets"""
    scopes = ["https://www.googleapis.com/auth/spreadsheets"]
    creds = Credentials.from_service_account_file(CREDS_FILE, scopes=scopes)
    client = gspread.authorize(creds)
    sheet = client.open_by_key(SHEET_ID)
    return sheet

def clean_column_name(col_name):
    """Clean column names by removing quotes and special characters"""
    if isinstance(col_name, str):
        # Remove quotes and special characters
        col_name = col_name.replace('"', '').replace("'", "").strip()
        # Replace spaces with underscores and make lowercase
        col_name = col_name.lower().replace(' ', '_')
        # Remove any remaining special characters
        col_name = ''.join(c for c in col_name if c.isalnum() or c == '_')
    return col_name

def is_accepted_comment(comment):
    """Check if comment indicates acceptance (handles emoji format)"""
    if pd.isna(comment) or comment == '':
        return False
    
    comment_str = str(comment).lower()
    
    # Check for various accepted formats
    if '✅' in comment_str and 'accepted' in comment_str:
        return True
    elif 'accepted' in comment_str:
        return True
    elif '✓' in comment_str and 'accepted' in comment_str:
        return True
    
    return False

def is_done_remark(remark):
    """Check if setting officer remark indicates completion"""
    if pd.isna(remark) or remark == '':
        return False
    
    remark_str = str(remark).lower().strip()
    return remark_str == 'done'

def load_and_deduplicate_sheet1():
    """Load and deduplicate Sheet1 data with manual header handling"""
    try:
        sheet = connect_google_sheets()
        worksheet = sheet.worksheet('Sheet1')
        
        # Get all values without automatic header processing
        all_values = worksheet.get_all_values()
        
        if len(all_values) < 1:
            return pd.DataFrame()
        
        # Manually process headers to handle duplicates
        raw_headers = all_values[0]
        
        # Clean and make headers unique
        cleaned_headers = []
        header_count = {}
        
        for header in raw_headers:
            clean_header = clean_column_name(header)
            if clean_header == '':
                clean_header = 'unnamed_column'
            
            # Handle duplicate headers
            if clean_header in header_count:
                header_count[clean_header] += 1
                clean_header = f"{clean_header}_{header_count[clean_header]}"
            else:
                header_count[clean_header] = 1
            
            cleaned_headers.append(clean_header)
        
        # Create DataFrame with manual headers
        if len(all_values) > 1:
            data_rows = all_values[1:]
            df = pd.DataFrame(data_rows, columns=cleaned_headers)
        else:
            df = pd.DataFrame(columns=cleaned_headers)
        
        # Create unique IDs
        df['unique_id'] = df.apply(lambda row: create_unique_id(row, 'sheet1'), axis=1)
        
        # Remove duplicates based on unique_id
        df = df.drop_duplicates(subset=['unique_id'], keep='last')
        
        # Convert timestamp if column exists
        timestamp_col = None
        for col in df.columns:
            if 'timestamp' in col or 'time' in col:
                timestamp_col = col
                break
        
        if timestamp_col:
            df[timestamp_col] = pd.to_datetime(df[timestamp_col], errors='coerce')
            
        st.success(f"Loaded {len(df)} unique records from Sheet1")
        return df
        
    except Exception as e:
        st.error(f"Error loading Sheet1 data: {e}")
        return pd.DataFrame()

def load_and_deduplicate_sheet2():
    """Load and deduplicate AcceptedData sheet with manual header handling"""
    try:
        sheet = connect_google_sheets()
        worksheet = sheet.worksheet('AcceptedData')
        
        # Get all values without automatic header processing
        all_values = worksheet.get_all_values()
        
        if len(all_values) < 1:
            return pd.DataFrame()
        
        # Manually process headers to handle duplicates
        raw_headers = all_values[0]
        
        # Clean and make headers unique
        cleaned_headers = []
        header_count = {}
        
        for header in raw_headers:
            clean_header = clean_column_name(header)
            if clean_header == '':
                clean_header = 'unnamed_column'
            
            # Handle duplicate headers
            if clean_header in header_count:
                header_count[clean_header] += 1
                clean_header = f"{clean_header}_{header_count[clean_header]}"
            else:
                header_count[clean_header] = 1
            
            cleaned_headers.append(clean_header)
        
        # Create DataFrame with manual headers
        if len(all_values) > 1:
            data_rows = all_values[1:]
            df = pd.DataFrame(data_rows, columns=cleaned_headers)
        else:
            df = pd.DataFrame(columns=cleaned_headers)
        
        # Create unique IDs
        df['unique_id'] = df.apply(lambda row: create_unique_id(row, 'sheet2'), axis=1)
        
        # Remove duplicates based on unique_id
        df = df.drop_duplicates(subset=['unique_id'], keep='last')
        
        # Convert timestamp if column exists
        timestamp_col = None
        for col in df.columns:
            if 'timestamp' in col or 'time' in col:
                timestamp_col = col
                break
        
        if timestamp_col:
            df[timestamp_col] = pd.to_datetime(df[timestamp_col], errors='coerce')
            
        st.success(f"Loaded {len(df)} unique records from AcceptedData")
        return df
        
    except Exception as e:
        st.error(f"Error loading AcceptedData: {e}")
        return pd.DataFrame()

def create_unique_id(row, sheet_source):
    """Create a unique identifier for each row to detect duplicates"""
    # Try to find key columns with flexible naming
    phone_col = None
    customer_col = None
    timestamp_col = None
    
    for col in row.index:
        if 'phone' in col:
            phone_col = col
        elif 'customer' in col or 'details' in col:
            customer_col = col
        elif 'timestamp' in col or 'time' in col:
            timestamp_col = col
    
    # Get values with fallbacks
    phone_val = str(row[phone_col]) if phone_col and phone_col in row else ''
    customer_val = str(row[customer_col]) if customer_col and customer_col in row else ''
    timestamp_val = str(row[timestamp_col]) if timestamp_col and timestamp_col in row else ''
    
    unique_string = f"{phone_val}_{customer_val}_{timestamp_val}_{sheet_source}"
    return hashlib.md5(unique_string.encode()).hexdigest()

def detect_cross_sheet_duplicates(df_sheet1, df_sheet2):
    """Detect and report duplicates between sheets"""
    if df_sheet1.empty or df_sheet2.empty:
        return set()
    
    sheet1_ids = set(df_sheet1['unique_id']) if 'unique_id' in df_sheet1.columns else set()
    sheet2_ids = set(df_sheet2['unique_id']) if 'unique_id' in df_sheet2.columns else set()
    
    cross_duplicates = sheet1_ids.intersection(sheet2_ids)
    
    if cross_duplicates:
        st.warning(f"Found {len(cross_duplicates)} potential cross-sheet duplicates")
        
        # Show duplicate details
        with st.expander("View Cross-Sheet Duplicates"):
            dup_sheet1 = df_sheet1[df_sheet1['unique_id'].isin(cross_duplicates)]
            dup_sheet2 = df_sheet2[df_sheet2['unique_id'].isin(cross_duplicates)]
            
            st.write("Sheet1 duplicates:")
            # Show available columns
            display_cols1 = [col for col in ['phone', 'customers_details', 'timestamp'] if col in dup_sheet1.columns]
            if display_cols1:
                st.dataframe(dup_sheet1[display_cols1].head())
            
            st.write("Sheet2 duplicates:")
            display_cols2 = [col for col in ['phone', 'customers_details', 'timestamp'] if col in dup_sheet2.columns]
            if display_cols2:
                st.dataframe(dup_sheet2[display_cols2].head())
    
    return cross_duplicates

def find_column_by_pattern(df, patterns):
    """Find column names that match given patterns"""
    for pattern in patterns:
        for col in df.columns:
            if any(p in col.lower() for p in pattern):
                return col
    return None

def calculate_customer_care_daily_analysis(df_sheet1):
    """Calculate daily analysis for customer care team"""
    if df_sheet1.empty:
        return {}, pd.DataFrame(), {}
    
    # Find relevant columns
    timestamp_col = find_column_by_pattern(df_sheet1, [['timestamp', 'time', 'date']])
    comments_col = find_column_by_pattern(df_sheet1, [['comment', 'status', 'action']])
    officer_col = find_column_by_pattern(df_sheet1, [['officer', 'agent', 'executive']])
    
    if not timestamp_col or not comments_col:
        return {}, pd.DataFrame(), {}
    
    # Ensure timestamp is datetime
    df_sheet1[timestamp_col] = pd.to_datetime(df_sheet1[timestamp_col], errors='coerce')
    
    # Extract date from timestamp
    df_sheet1['date'] = df_sheet1[timestamp_col].dt.date
    
    # Daily analysis - total customers and acceptance rate
    daily_stats = df_sheet1.groupby('date').agg({
        comments_col: 'count',
        'unique_id': 'count'
    }).rename(columns={comments_col: 'total_customers', 'unique_id': 'total_records'})
    
    # Calculate accepted customers per day
    accepted_mask = df_sheet1[comments_col].apply(is_accepted_comment)
    accepted_daily = df_sheet1[accepted_mask].groupby('date').size()
    daily_stats['accepted_customers'] = accepted_daily
    daily_stats['accepted_customers'] = daily_stats['accepted_customers'].fillna(0)
    
    # Calculate acceptance rate per day
    daily_stats['acceptance_rate'] = (daily_stats['accepted_customers'] / daily_stats['total_customers'] * 100).round(2)
    
    # Officer performance analysis
    officer_performance = {}
    if officer_col:
        # Overall officer performance
        officer_stats = df_sheet1[accepted_mask].groupby(officer_col).agg({
            'unique_id': 'count',
            comments_col: 'count'
        }).rename(columns={'unique_id': 'accepted_customers', comments_col: 'total_processed'})
        
        # Calculate officer daily performance
        officer_daily = df_sheet1[accepted_mask].groupby([officer_col, 'date']).size().reset_index()
        officer_daily.columns = [officer_col, 'date', 'accepted_count']
        
        # Calculate daily performance per officer - FIXED VERSION
        officer_daily_performance = df_sheet1.groupby(['date', officer_col]).apply(
            lambda x: pd.Series({
                'total_customers': len(x),
                'accepted_customers': x[comments_col].apply(is_accepted_comment).sum(),
                'acceptance_rate': (x[comments_col].apply(is_accepted_comment).sum() / len(x) * 100) if len(x) > 0 else 0
            }), include_groups=False  # This fixes the warning
        ).reset_index()
        
        officer_performance = {
            'overall': officer_stats,
            'daily': officer_daily,
            'daily_detailed': officer_daily_performance
        }
    
    return daily_stats.to_dict('index'), daily_stats, officer_performance

def calculate_setting_officer_daily_analysis(df_sheet2):
    """Calculate daily analysis for setting officers from AcceptedData sheet"""
    if df_sheet2.empty:
        return {}, pd.DataFrame(), {}
    
    # Find relevant columns in AcceptedData sheet - using exact column names
    timestamp_col = find_column_by_pattern(df_sheet2, [['timestamp', 'time', 'date']])
    setting_officer_col = find_column_by_pattern(df_sheet2, [['setting_officer']])  # Exact match for setting officer
    setting_remarks_col = find_column_by_pattern(df_sheet2, [['setting_officer_remarks']])  # Exact match for remarks
    
    if not timestamp_col:
        st.error("❌ Timestamp column not found in AcceptedData sheet")
        return {}, pd.DataFrame(), {}
    if not setting_officer_col:
        st.error("❌ 'setting officer' column not found in AcceptedData sheet")
        return {}, pd.DataFrame(), {}
    if not setting_remarks_col:
        st.error("❌ 'setting officer remarks' column not found in AcceptedData sheet")
        return {}, pd.DataFrame(), {}
    
    # Ensure timestamp is datetime
    df_sheet2[timestamp_col] = pd.to_datetime(df_sheet2[timestamp_col], errors='coerce')
    
    # Extract date from timestamp
    df_sheet2['date'] = df_sheet2[timestamp_col].dt.date
    
    # Daily analysis for setting officers - count assignments per day
    daily_stats = df_sheet2.groupby('date').agg({
        setting_officer_col: 'count',
        'unique_id': 'count'
    }).rename(columns={setting_officer_col: 'total_assignments', 'unique_id': 'total_records'})
    
    # Calculate completed assignments per day (where remarks = 'done')
    completed_mask = df_sheet2[setting_remarks_col].apply(is_done_remark)
    completed_daily = df_sheet2[completed_mask].groupby('date').size()
    daily_stats['completed_assignments'] = completed_daily
    daily_stats['completed_assignments'] = daily_stats['completed_assignments'].fillna(0)
    
    # Calculate completion rate per day
    daily_stats['completion_rate'] = (daily_stats['completed_assignments'] / daily_stats['total_assignments'] * 100).round(2)
    
    # Setting officer performance analysis
    setting_officer_performance = {}
    
    # Overall setting officer performance
    setting_officer_stats = df_sheet2.groupby(setting_officer_col).agg({
        'unique_id': 'count',
        setting_remarks_col: 'count'
    }).rename(columns={'unique_id': 'total_assignments', setting_remarks_col: 'total_records'})
    
    # Calculate completed assignments per officer
    completed_by_officer = df_sheet2[completed_mask].groupby(setting_officer_col).size()
    setting_officer_stats['completed_assignments'] = completed_by_officer
    setting_officer_stats['completed_assignments'] = setting_officer_stats['completed_assignments'].fillna(0)
    
    # Calculate completion rate per officer
    setting_officer_stats['completion_rate'] = (setting_officer_stats['completed_assignments'] / setting_officer_stats['total_assignments'] * 100).round(2)
    
    # Calculate setting officer daily performance - FIXED VERSION
    setting_officer_daily = df_sheet2.groupby(['date', setting_officer_col]).apply(
        lambda x: pd.Series({
            'total_assignments': len(x),
            'completed_assignments': x[setting_remarks_col].apply(is_done_remark).sum(),
            'completion_rate': (x[setting_remarks_col].apply(is_done_remark).sum() / len(x) * 100) if len(x) > 0 else 0
        }), include_groups=False  # This fixes the warning
    ).reset_index()
    
    setting_officer_performance = {
        'overall': setting_officer_stats,
        'daily_detailed': setting_officer_daily
    }
    
    st.success(f"✅ Setting Officers Analysis Complete: {len(daily_stats)} days of data processed")
    return daily_stats.to_dict('index'), daily_stats, setting_officer_performance

def calculate_metrics(df_sheet1, df_sheet2, cross_duplicates):
    """Calculate all metrics for the dashboard with duplicate handling"""
    
    # Get today's date
    today = datetime.now().date()
    yesterday = today - timedelta(days=1)
    
    # Remove cross-sheet duplicates from calculations
    if cross_duplicates:
        df_sheet1_clean = df_sheet1[~df_sheet1['unique_id'].isin(cross_duplicates)]
        df_sheet2_clean = df_sheet2[~df_sheet2['unique_id'].isin(cross_duplicates)]
    else:
        df_sheet1_clean = df_sheet1
        df_sheet2_clean = df_sheet2
    
    # Calculate daily analysis for both teams
    customer_care_daily_dict, customer_care_daily_stats, customer_care_performance = calculate_customer_care_daily_analysis(df_sheet1_clean)
    setting_officer_daily_dict, setting_officer_daily_stats, setting_officer_performance = calculate_setting_officer_daily_analysis(df_sheet2_clean)
    
    # Sheet1 Metrics (Customer Care)
    total_customers = len(df_sheet1_clean)
    
    # Find comments column with flexible naming
    comments_col = find_column_by_pattern(df_sheet1_clean, [['comment', 'status', 'action']])
    
    # Acceptance rate from Sheet1 using the new function
    acceptance_rate = 0
    acceptance_count = 0
    if comments_col and comments_col in df_sheet1_clean.columns:
        accepted_mask = df_sheet1_clean[comments_col].apply(is_accepted_comment)
        acceptance_count = accepted_mask.sum()
        acceptance_rate = (acceptance_count / total_customers * 100) if total_customers > 0 else 0
    
    # Pending reviews (Accepted but not processed in Sheet2)
    pending_reviews = 0
    if comments_col and comments_col in df_sheet1_clean.columns:
        accepted_customers = df_sheet1_clean[df_sheet1_clean[comments_col].apply(is_accepted_comment)]
        
        # Get unique identifiers for comparison
        accepted_ids = set(accepted_customers['unique_id']) if 'unique_id' in accepted_customers.columns else set()
        sheet2_ids = set(df_sheet2_clean['unique_id']) if 'unique_id' in df_sheet2_clean.columns else set()
        
        pending_reviews = len(accepted_ids - sheet2_ids)
    
    # Today's activity (unique entries from today)
    today_activity = 0
    timestamp_col = find_column_by_pattern(df_sheet1_clean, [['timestamp', 'time', 'date']])
    if timestamp_col and timestamp_col in df_sheet1_clean.columns:
        today_activity = len(df_sheet1_clean[pd.to_datetime(df_sheet1_clean[timestamp_col], errors='coerce').dt.date == today])
    else:
        today_activity = len(df_sheet1_clean)
    
    # Status distribution (using cleaned data)
    status_distribution = {'Accepted': 0, 'Hapokel': 0, 'Contacted': 0}
    if comments_col and comments_col in df_sheet1_clean.columns:
        # Count different status types
        status_counts = {}
        total = len(df_sheet1_clean)
        
        # Count accepted (using our function)
        accepted_count = df_sheet1_clean[comments_col].apply(is_accepted_comment).sum()
        status_counts['Accepted'] = accepted_count
        
        # Count other statuses
        for comment in df_sheet1_clean[comments_col]:
            comment_str = str(comment).lower()
            if 'hapokel' in comment_str:
                status_counts['Hapokel'] = status_counts.get('Hapokel', 0) + 1
            elif 'contacted' in comment_str:
                status_counts['Contacted'] = status_counts.get('Contacted', 0) + 1
        
        # Calculate percentages
        for status in ['Accepted', 'Hapokel', 'Contacted']:
            status_distribution[status] = (status_counts.get(status, 0) / total * 100) if total > 0 else 0
    
    # iPhone models distribution (using cleaned data)
    model_col = find_column_by_pattern(df_sheet1_clean, [['model', 'iphone', 'i_model']])
    if model_col and model_col in df_sheet1_clean.columns:
        iphone_models = df_sheet1_clean[model_col].value_counts().head(3)
    else:
        iphone_models = pd.Series()
    
    # Officer performance (from cleaned Sheet1)
    officer_col = find_column_by_pattern(df_sheet1_clean, [['officer', 'agent', 'executive']])
    if officer_col and officer_col in df_sheet1_clean.columns and comments_col:
        accepted_mask = df_sheet1_clean[comments_col].apply(is_accepted_comment)
        officer_perf_data = df_sheet1_clean[accepted_mask][officer_col].value_counts()
    else:
        officer_perf_data = pd.Series()
    
    # Setting officer performance (from cleaned Sheet2)
    setting_remarks_col = find_column_by_pattern(df_sheet2_clean, [['setting_officer_remarks']])
    setting_officer_col = find_column_by_pattern(df_sheet2_clean, [['setting_officer']])
    
    if setting_remarks_col and setting_remarks_col in df_sheet2_clean.columns and setting_officer_col:
        completed_mask = df_sheet2_clean[setting_remarks_col].apply(is_done_remark)
        setting_officer_perf_data = df_sheet2_clean[completed_mask][setting_officer_col].value_counts()
    else:
        setting_officer_perf_data = pd.Series()
    
    return {
        'total_customers': total_customers,
        'acceptance_rate': acceptance_rate,
        'pending_reviews': pending_reviews,
        'today_activity': today_activity,
        'status_distribution': status_distribution,
        'iphone_models': iphone_models,
        'officer_performance': officer_perf_data,
        'setting_officer_performance': setting_officer_perf_data,
        'duplicate_count': len(cross_duplicates),
        'sheet1_clean_count': len(df_sheet1_clean),
        'sheet2_clean_count': len(df_sheet2_clean),
        'customer_care_daily': customer_care_daily_stats,
        'setting_officer_daily': setting_officer_daily_stats,
        'customer_care_detailed': customer_care_performance,
        'setting_officer_detailed': setting_officer_performance
    }

def create_dashboard():
    st.set_page_config(page_title="iPhone CRM Dashboard", layout="wide")
    
    # Custom CSS to match the design
    st.markdown("""
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .metric-value {
        font-size: 24px;
        font-weight: bold;
        color: #1f77b4;
    }
    .metric-change {
        font-size: 14px;
        font-weight: normal;
    }
    .up { color: #00ff00; }
    .down { color: #ff0000; }
    .duplicate-warning {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 5px;
        padding: 10px;
        margin: 10px 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.title("iPhone CRM Dashboard")
    st.subheader("Real-time analytics and insights")
    
    # Load and deduplicate data
    with st.spinner("Loading and deduplicating data..."):
        df_sheet1 = load_and_deduplicate_sheet1()
        df_sheet2 = load_and_deduplicate_sheet2()
    
    if df_sheet1.empty:
        st.warning("No data found in Sheet1. Please check your Google Sheets configuration.")
        return
    
    # Detect cross-sheet duplicates
    cross_duplicates = detect_cross_sheet_duplicates(df_sheet1, df_sheet2)
    
    # Calculate metrics with duplicate handling
    metrics = calculate_metrics(df_sheet1, df_sheet2, cross_duplicates)
    
    # Show duplicate summary
    if metrics['duplicate_count'] > 0:
        st.markdown(f"""
        <div class="duplicate-warning">
            ⚠️ Found {metrics['duplicate_count']} cross-sheet duplicates. These have been excluded from calculations.
            Clean records: Sheet1 ({metrics['sheet1_clean_count']}), Sheet2 ({metrics['sheet2_clean_count']})
        </div>
        """, unsafe_allow_html=True)
    
    # Main metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div>Total Customers</div>
            <div class="metric-value">{metrics['total_customers']}</div>
            <div class="metric-change up">↑ 12% from yesterday</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div>Acceptance Rate</div>
            <div class="metric-value">{metrics['acceptance_rate']:.1f}%</div>
            <div class="metric-change up">↑ 5% from yesterday</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div>Pending Reviews</div>
            <div class="metric-value">{metrics['pending_reviews']}</div>
            <div class="metric-change down">↓ 8% from yesterday</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div>Today's Activity</div>
            <div class="metric-value">{metrics['today_activity']}</div>
            <div class="metric-change up">↑ 15% from yesterday</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Daily Analysis Section - Customer Care
    st.markdown("## 📊 Customer Care Daily Performance")
    
    if not metrics['customer_care_daily'].empty:
        col9, col10 = st.columns(2)
        
        with col9:
            st.markdown("### Daily Acceptance Rate Trend")
            
            # Line chart for daily acceptance rate
            fig_daily = px.line(metrics['customer_care_daily'].reset_index(), 
                               x='date', y='acceptance_rate',
                               title='Daily Acceptance Rate Trend',
                               labels={'date': 'Date', 'acceptance_rate': 'Acceptance Rate (%)'})
            fig_daily.update_layout(height=400)
            st.plotly_chart(fig_daily, use_container_width=True)
        
        with col10:
            st.markdown("### Daily Customer Volume by Officer")
            
            # Individual bar chart for daily customer volume by officer (NOT stacked)
            if 'daily_detailed' in metrics['customer_care_detailed'] and not metrics['customer_care_detailed']['daily_detailed'].empty:
                officer_col = find_column_by_pattern(df_sheet1, [['officer', 'agent', 'executive']])
                if officer_col:
                    # Create individual bars for each officer (grouped by date)
                    fig_volume_individual = px.bar(
                        metrics['customer_care_detailed']['daily_detailed'],
                        x='date',
                        y='total_customers',
                        color=officer_col,
                        title='Daily Customer Volume by Officer',
                        labels={'date': 'Date', 'total_customers': 'Number of Customers'},
                        barmode='group'  # This creates individual bars side by side
                    )
                    fig_volume_individual.update_layout(
                        height=400,
                        xaxis_title='Date',
                        yaxis_title='Number of Customers',
                        legend_title='Officer',
                        bargap=0.3,  # Increased space between bars of different dates
                        bargroupgap=0.05  # Reduced space between bars of the same date
                    )
                    # Increase bar width
                    fig_volume_individual.update_traces(width=0.8)  # Increased bar width to 70%
                    st.plotly_chart(fig_volume_individual, use_container_width=True)
            else:
                # Fallback to simple volume chart if detailed data is not available
                fig_volume = go.Figure()
                fig_volume.add_trace(go.Bar(
                    x=metrics['customer_care_daily'].index,
                    y=metrics['customer_care_daily']['total_customers'],
                    name='Total Customers',
                    marker_color='lightblue'
                ))
                fig_volume.add_trace(go.Bar(
                    x=metrics['customer_care_daily'].index,
                    y=metrics['customer_care_daily']['accepted_customers'],
                    name='Accepted Customers',
                    marker_color='green'
                ))
                fig_volume.update_layout(
                    title='Daily Customer Volume',
                    xaxis_title='Date',
                    yaxis_title='Number of Customers',
                    height=400,
                    barmode='group'
                )
                st.plotly_chart(fig_volume, use_container_width=True)
        
        # Customer Care daily stats table
        st.markdown("### Customer Care Daily Statistics")
        display_daily_stats = metrics['customer_care_daily'].reset_index()
        display_daily_stats['date'] = display_daily_stats['date'].astype(str)
        st.dataframe(display_daily_stats.style.format({
            'acceptance_rate': '{:.1f}%',
            'total_customers': '{:.0f}',
            'accepted_customers': '{:.0f}'
        }))
    
    # Daily Analysis Section - Setting Officers
    st.markdown("## ⚙️ Setting Officers Daily Performance")
    
    if not metrics['setting_officer_daily'].empty:
        col11, col12 = st.columns(2)
        
        with col11:
            st.markdown("### Daily Completion Rate Trend")
            
            # Line chart for daily completion rate
            fig_completion = px.line(metrics['setting_officer_daily'].reset_index(), 
                                   x='date', y='completion_rate',
                                   title='Daily Completion Rate Trend',
                                   labels={'date': 'Date', 'completion_rate': 'Completion Rate (%)'})
            fig_completion.update_layout(height=400)
            st.plotly_chart(fig_completion, use_container_width=True)
        
        with col12:
            st.markdown("### Daily Assignments by Setting Officer")
            
            # Stacked bar chart for daily assignments by setting officer
            if 'daily_detailed' in metrics['setting_officer_detailed'] and not metrics['setting_officer_detailed']['daily_detailed'].empty:
                setting_officer_col = find_column_by_pattern(df_sheet2, [['setting_officer']])
                if setting_officer_col:
                    # Create a color map for setting officers
                    unique_setting_officers = metrics['setting_officer_detailed']['daily_detailed'][setting_officer_col].unique()
                    colors = px.colors.qualitative.Pastel
                    color_map = {officer: colors[i % len(colors)] for i, officer in enumerate(unique_setting_officers)}
                    
                    fig_assignments_stacked = px.bar(
                        metrics['setting_officer_detailed']['daily_detailed'],
                        x='date',
                        y='total_assignments',
                        color=setting_officer_col,
                        title='Daily Assignments by Setting Officer',
                        labels={'date': 'Date', 'total_assignments': 'Number of Assignments'},
                        color_discrete_map=color_map
                    )
                    fig_assignments_stacked.update_layout(height=400, barmode='stack')
                    st.plotly_chart(fig_assignments_stacked, use_container_width=True)
        
        # Setting Officer daily stats table
        st.markdown("### Setting Officers Daily Statistics")
        display_setting_stats = metrics['setting_officer_daily'].reset_index()
        display_setting_stats['date'] = display_setting_stats['date'].astype(str)
        st.dataframe(display_setting_stats.style.format({
            'completion_rate': '{:.1f}%',
            'total_assignments': '{:.0f}',
            'completed_assignments': '{:.0f}'
        }))
        
        # Setting Officer Performance Summary
        st.markdown("### Setting Officer Performance Summary")
        if 'overall' in metrics['setting_officer_detailed'] and not metrics['setting_officer_detailed']['overall'].empty:
            setting_officer_summary = metrics['setting_officer_detailed']['overall'].reset_index()
            setting_officer_col = find_column_by_pattern(df_sheet2, [['setting_officer']])
            if setting_officer_col:
                setting_officer_summary = setting_officer_summary.rename(columns={setting_officer_col: 'Setting Officer'})
                st.dataframe(setting_officer_summary.style.format({
                    'completion_rate': '{:.1f}%',
                    'total_assignments': '{:.0f}',
                    'completed_assignments': '{:.0f}'
                }))
    else:
        st.info("No setting officer data available in AcceptedData sheet")
        st.write("Please check if the AcceptedData sheet contains:")
        st.write("- 'setting officer' column with setting officer names")
        st.write("- 'setting officer remarks' column with 'Done' comments")
        st.write("- 'time stamp' column for daily analysis")
    
    # Second row: Charts and distributions
    col5, col6 = st.columns(2)
    
    with col5:
        st.markdown("### Status Distribution")
        
        # Status distribution chart
        status_data = metrics['status_distribution']
        fig_status = go.Figure(data=[
            go.Pie(labels=list(status_data.keys()), 
                  values=list(status_data.values()),
                  hole=.3)
        ])
        fig_status.update_layout(height=300)
        st.plotly_chart(fig_status, use_container_width=True)
        
        # Status list
        st.markdown("""
        - ✓ Accepted  {:.1f}%
        - ✗ Hapokel  {:.1f}%
        - ● Contacted  {:.1f}%
        """.format(status_data.get('Accepted', 0), 
                  status_data.get('Hapokel', 0), 
                  status_data.get('Contacted', 0)))
    
    with col6:
        st.markdown("### Popular iPhone Models")
        
        # iPhone models chart
        if not metrics['iphone_models'].empty:
            fig_iphone = px.bar(x=metrics['iphone_models'].index, 
                               y=metrics['iphone_models'].values,
                               labels={'x': 'iPhone Model', 'y': 'Count'})
            fig_iphone.update_layout(height=300)
            st.plotly_chart(fig_iphone, use_container_width=True)
            
            # iPhone models list
            for model, count in metrics['iphone_models'].items():
                percentage = (count / metrics['total_customers'] * 100) if metrics['total_customers'] > 0 else 0
                st.markdown(f"- {model}  {count} ({percentage:.1f}%)")
        else:
            st.info("No iPhone model data available")
    
    # Third row: Officer Performance
    st.markdown("### Team Performance Summary")
    
    col7, col8 = st.columns(2)
    
    with col7:
        st.markdown("#### Customer Care Officers")
        if not metrics['officer_performance'].empty:
            for officer, count in metrics['officer_performance'].items():
                st.markdown(f"- **{officer}**: {count} accepted")
            
            # Officer performance chart
            if len(metrics['officer_performance']) > 0:
                fig_officer = px.bar(
                    x=metrics['officer_performance'].index,
                    y=metrics['officer_performance'].values,
                    title='Customer Care Officer Performance',
                    labels={'x': 'Officer', 'y': 'Accepted Customers'}
                )
                st.plotly_chart(fig_officer, use_container_width=True)
        else:
            st.info("No officer performance data available")
    
    with col8:
        st.markdown("#### Setting Officers")
        if not metrics['setting_officer_performance'].empty:
            for officer, count in metrics['setting_officer_performance'].items():
                st.markdown(f"- **{officer}**: {count} completed")
            
            # Setting officer performance chart
            if len(metrics['setting_officer_performance']) > 0:
                fig_setting_officer = px.bar(
                    x=metrics['setting_officer_performance'].index,
                    y=metrics['setting_officer_performance'].values,
                    title='Setting Officer Performance',
                    labels={'x': 'Setting Officer', 'y': 'Completed Assignments'}
                )
                st.plotly_chart(fig_setting_officer, use_container_width=True)
        else:
            st.info("No setting officer performance data available")
    
    # Data preview with duplicate information
    with st.expander("View Data Details & Duplicates"):
        tab1, tab2, tab3 = st.tabs(["Clean Customer Care Data", "Clean Accepted Data", "Duplicate Analysis"])
        
        with tab1:
            st.write(f"Showing {len(df_sheet1)} records (after deduplication)")
            st.write("Columns found:", list(df_sheet1.columns))
            # Show comments column sample to verify emoji handling
            comments_col = find_column_by_pattern(df_sheet1, [['comment', 'status', 'action']])
            if comments_col:
                st.write(f"Sample comments: {df_sheet1[comments_col].head(10).tolist()}")
            st.dataframe(df_sheet1.head(20))
        
        with tab2:
            st.write(f"Showing {len(df_sheet2)} records (after deduplication)")
            st.write("Columns found:", list(df_sheet2.columns))
            # Show setting officer remarks sample
            setting_remarks_col = find_column_by_pattern(df_sheet2, [['setting_officer_remarks']])
            if setting_remarks_col:
                st.write(f"Sample setting officer remarks: {df_sheet2[setting_remarks_col].head(10).tolist()}")
            st.dataframe(df_sheet2.head(20))
        
        with tab3:
            st.write("Duplicate Analysis")
            if cross_duplicates:
                st.write(f"Total cross-sheet duplicates found: {len(cross_duplicates)}")
            else:
                st.success("No cross-sheet duplicates detected!")

if __name__ == "__main__":
    create_dashboard()
