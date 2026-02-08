import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# 配置FastAPI后端URL
API_URL = "http://localhost:8000"

# 设置页面标题和布局
st.set_page_config(page_title="Data Pipeline Platform", layout="wide")

# 页面标题
st.title("Data Pipeline Platform")

# 侧边栏
st.sidebar.title("Function Navigation")

# 初始化会话状态
if 'current_option' not in st.session_state:
    st.session_state.current_option = "File Import"

# 使用按钮代替选择框
if st.sidebar.button("File Import", use_container_width=True, key="btn_file_import"):
    st.session_state.current_option = "File Import"
if st.sidebar.button("Data Reports", use_container_width=True, key="btn_data_reports"):
    st.session_state.current_option = "Data Reports"

# File Import Function
if st.session_state.current_option == "File Import":
    st.header("Excel/CSV File Import")
    st.write("Upload Excel or CSV files, the system will automatically import them into the database")
    
    # File Uploader
    uploaded_file = st.file_uploader("Select File", type=["xlsx", "csv"])
    
    if uploaded_file is not None:
        # Display File Information
        st.write(f"File Name: {uploaded_file.name}")
        st.write(f"File Size: {uploaded_file.size} bytes")
        
        # File Content Preview
        st.subheader("File Content Preview")
        if uploaded_file.name.endswith('.xlsx'):
            df_preview = pd.read_excel(uploaded_file)
        else:
            df_preview = pd.read_csv(uploaded_file)
        st.dataframe(df_preview.head(10), width='stretch')  # Show first 10 rows only
        
        # Upload Button
        if st.button("Upload and Import to Database"):
            with st.spinner("Uploading and processing file..."):
                # Reset file pointer to the beginning
                uploaded_file.seek(0)
                # Send request to FastAPI backend
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                try:
                    response = requests.post(f"{API_URL}/upload/", files=files)
                    response.raise_for_status()  # Check response status
                    result = response.json()
                    
                    # Display success message
                    st.success(result["message"])
                    st.write(f"Imported Table: {os.path.splitext(uploaded_file.name)[0].lower()}")
                    st.write(f"Columns: {len(result['columns'])}")
                    st.write(f"Rows: {result['rows']}")
                    
                except requests.exceptions.RequestException as e:
                    st.error(f"Upload Failed: {str(e)}")

# Data Reports Function
elif st.session_state.current_option == "Data Reports":
    st.header("Data Reports")
    st.write("Select a table from the database and generate reports")
    
    # Get List of Tables in Database
    try:
        response = requests.get(f"{API_URL}/tables/")
        response.raise_for_status()
        tables = response.json()["tables"]
        
        if tables:
            # 检查是否有state_population表，如果有则显示地区人口分析看板
            if "state_population" in tables:
                st.subheader("Regional Population Analysis")
                st.write("Click the button below to view the complete regional population analysis dashboard")
                
                if st.button("View Regional Population Dashboard", key="show_dashboard"):
                    with st.spinner("Loading regional population analysis data..."):
                        # Get state_population table data
                        response = requests.get(f"{API_URL}/table/state_population")
                        response.raise_for_status()
                        table_data = response.json()
                        
                        # Convert data to DataFrame
                        df = pd.DataFrame(table_data["data"])
                        
                        # Ensure population column is numeric type
                        df["population"] = pd.to_numeric(df["population"])
                        
                        # Add year selection control
                        st.subheader("Year Filter")
                        # Get all unique years from the data
                        years = sorted(df["year"].unique())
                        # Create year selection dropdown
                        selected_year = st.selectbox("Select Year", years)
                        
                        # Filter data by selected year
                        df_filtered = df[df["year"] == selected_year]
                        
                        # Create two-column layout
                        col1, col2 = st.columns(2)
                        
                        # 1: Bar Chart: x-axis is state_region, y-axis is sum of population grouped by state_region
                        with col1:
                            st.subheader("Total Population by Region (Top 10)")
                            df_bar = df_filtered.groupby("state_region", as_index=False)["population"].sum()
                            # Sort by population descending and get top 10
                            df_bar = df_bar.sort_values(by="population", ascending=False).head(10)
                            
                            # Create new column with population in millions for better readability
                            df_bar["population_millions"] = df_bar["population"] / 1000000
                            
                            fig_bar = px.bar(df_bar, x="state_region", y="population_millions", 
                                            title="Total Population by Region (Top 10)", 
                                            labels={"state_region": "Region", "population_millions": "Total Population (Millions)"},
                                            text="population_millions")
                            # Customize text position and format (show 1 decimal place)
                            fig_bar.update_traces(texttemplate='%{text:.1f}M', textposition='outside')
                            # Adjust layout to make room for text labels
                            fig_bar.update_layout(yaxis_tickformat='.1f', margin=dict(b=150))
                            st.plotly_chart(fig_bar, use_container_width=True, height=350)
                        
                        # 2: Pie Chart: dimension is ages, metric is sum of population grouped by ages
                        with col2:
                            st.subheader("Population Distribution by Age Group")
                            df_pie = df_filtered.groupby("ages", as_index=False)["population"].sum()
                            fig_pie = px.pie(df_pie, names="ages", values="population", 
                                            title="Population Distribution by Age Group", 
                                            labels={"ages": "Age Group", "population": "Total Population"})
                            st.plotly_chart(fig_pie, use_container_width=True, height=350)
                        
                        # Create two-column layout
                        col3, col4 = st.columns(2)
                        
                        # 3: Line Chart: x-axis is year, y-axis is sum of population grouped by year
                        with col3:
                            st.subheader("Population Change Trend")
                            # For line chart, we need to use the original df to show trend across years
                            df_line = df.groupby("year", as_index=False)["population"].sum()
                            fig_line = px.line(df_line, x="year", y="population", 
                                            title="Population Change Trend", 
                                            labels={"year": "Year", "population": "Total Population"},
                                            markers=True)  # Add markers to show data points at each point
                            st.plotly_chart(fig_line, use_container_width=True, height=350)
                        
                        # 4: Population Distribution: group by state_region, calculate population for different regions
                        with col4:
                            st.subheader("Regional Population Distribution")
                            df_treemap = df_filtered.groupby("state_region", as_index=False)["population"].sum()
                            # Create a treemap for better visualization of population distribution
                            fig_treemap = px.treemap(df_treemap, path=["state_region"], values="population",
                                                title="Regional Population Distribution",
                                                labels={"state_region": "Region", "population": "Total Population"},
                                                color="population",
                                                color_continuous_scale="YlOrRd")
                            st.plotly_chart(fig_treemap, use_container_width=True, height=350)
                        

            
            # Select Table
            selected_table = st.selectbox("Select Table", tables)
            
            if selected_table:
                # Get Table Data
                with st.spinner(f"Loading data from table {selected_table}..."):
                    response = requests.get(f"{API_URL}/table/{selected_table}")
                    response.raise_for_status()
                    table_data = response.json()
                    
                    # Convert data to DataFrame
                    df = pd.DataFrame(table_data["data"])
                    
                    # Display full table data
                    st.subheader(f"{selected_table} Table Data")
                    st.dataframe(df, width='stretch')
                    

                    

        else:
            st.warning("No tables in the database, please import files first")
    except requests.exceptions.RequestException as e:
        st.error(f"Failed to get table list: {str(e)}")
