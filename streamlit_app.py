import streamlit as st
import pandas as pd
from datetime import datetime
import fitz  # PyMuPDF
import io
import tempfile
import os

# Page configuration
st.set_page_config(
    page_title="Freezer Temperature Monitor", page_icon="❄️", layout="wide"
)

# Title and description
st.title("❄️ Fridge & Freezer Temperature Monitor")
st.markdown(
    "Upload your temperature CSV file to analyze and generate reports for both fridge and freezer."
)

# File upload section
st.header("📁 Upload CSV File")
uploaded_file = st.file_uploader(
    "Choose a CSV file",
    type=["csv"],
    help="Upload a CSV file with temperature data (fridge or freezer). File must have Index, Date, Time, and Readings(F) columns.",
    accept_multiple_files=False,
)

if uploaded_file is not None:
    try:
        # First, validate the CSV file structure
        st.header("🔍 File Validation")

        # Read the first few rows to check headers
        sample_df = pd.read_csv(uploaded_file, nrows=5)

        # Check if file has enough rows
        if len(sample_df) < 3:
            st.error(
                "❌ Invalid file: CSV must have at least 3 rows (including headers)"
            )
            st.error(
                "Your file only has {} rows. Please check the file format.".format(
                    len(sample_df)
                )
            )
            st.stop()

        # Check if the expected columns exist after skipping 2 rows
        expected_columns = ["Index", "Date", "Time", "Readings(F)"]

        # Read the actual data with skiprows=2
        df = pd.read_csv(uploaded_file, skiprows=2)

        # Validate column count
        if len(df.columns) != 4:
            st.error(
                f"❌ Invalid file structure: Expected 4 columns, found {len(df.columns)}"
            )
            st.error(f"Expected columns: {expected_columns}")
            st.stop()

        # Check if we can rename columns (basic validation)
        try:
            df.columns = expected_columns
        except Exception as e:
            st.error(f"❌ Error setting column names: {str(e)}")
            st.stop()

        # Validate data types and content
        try:
            # Check if Date column can be parsed
            pd.to_datetime(df["Date"] + " " + df["Time"])
        except Exception as e:
            st.error("❌ Invalid date/time format in CSV")
            st.error("Expected format: MM/DD/YYYY for dates, HH:MM:SS for times")
            st.stop()

        # Check if temperature column contains numeric data
        if not pd.to_numeric(df["Readings(F)"], errors="coerce").notna().any():
            st.error("❌ Temperature column must contain numeric values")
            st.stop()

        st.success("✅ CSV file validation passed!")

        # Show file structure info
        st.info(f"📊 **File Structure**: {len(df)} rows of data found")
        st.info(f"📋 **Columns**: {list(df.columns)}")

        # Add device type detection
        st.header("🔍 Device Type Detection")
        device_type = st.selectbox(
            "Select the device type:",
            options=["Freezer", "Fridge"],
            index=0,
            help="Choose whether this is freezer or fridge temperature data",
        )

        # Convert Date and Time to datetime
        df["Datetime"] = pd.to_datetime(df["Date"] + " " + df["Time"])

        # Add month column for filtering
        df["Month"] = df["Datetime"].dt.month
        df["Month_Name"] = df["Datetime"].dt.strftime("%B %Y")

        # Show date range debugging info
        st.info(
            f"📅 **Full data date range**: {df['Datetime'].min().strftime('%B %d, %Y')} to {df['Datetime'].max().strftime('%B %d, %Y')}"
        )
        st.info(f"📊 **Total data points**: {len(df)} readings")

        # Convert Fahrenheit to Celsius
        df["Temp_C"] = (df["Readings(F)"] - 32) * 5 / 9

        st.success(
            f"✅ File uploaded successfully! Loaded {len(df)} temperature readings."
        )

        # Display dataframe head
        st.header("📊 Data Preview")
        st.dataframe(df.head(), use_container_width=True)

        # Show first few dates for debugging
        st.subheader("🔍 First Few Dates in Data")
        preview_dates = df[["Date", "Time", "Datetime"]].head(10)
        st.dataframe(preview_dates, use_container_width=True)

        # Month selection
        st.header("📅 Filter by Month")
        # Sort months by datetime order, not alphabetically
        available_months = (
            df.drop_duplicates("Month_Name")
            .sort_values("Datetime")["Month_Name"]
            .tolist()
        )

        # Show available months for debugging
        st.info(f"📅 **Available months in your data**: {', '.join(available_months)}")

        selected_month = st.selectbox(
            "Select a month to analyze:", options=available_months, index=0
        )

        # Filter data by selected month (use Month_Name instead of Month number)
        df_filtered = df[df["Month_Name"] == selected_month]

        # Show filtering results for debugging
        st.info(
            f"📊 **Filtered data**: {len(df_filtered)} readings for {selected_month}"
        )
        st.info(
            f"📅 **Date range**: {df_filtered['Date'].min()} to {df_filtered['Date'].max()}"
        )

        # Temperature unit toggle
        st.header("🌡️ Temperature Units")
        use_celsius = st.toggle("Show temperatures in Celsius", value=True)

        if use_celsius:
            temp_col = "Temp_C"
            temp_unit = "°C"
            # Show both F and C for comparison
            st.info(
                f"🌡️ Showing temperatures in Celsius. Original Fahrenheit values: {df_filtered['Readings(F)'].min():.1f}°F - {df_filtered['Readings(F)'].max():.1f}°F"
            )
        else:
            temp_col = "Readings(F)"
            temp_unit = "°F"
            # Show both F and C for comparison
            st.info(
                f"🌡️ Showing temperatures in Fahrenheit. Converted Celsius values: {df_filtered['Temp_C'].min():.1f}°C - {df_filtered['Temp_C'].max():.1f}°C"
            )

        # Display filtered data
        st.header(f"📈 {selected_month} {device_type} Temperature Data")
        st.dataframe(
            df_filtered[["Date", "Time", temp_col]].head(10), use_container_width=True
        )

        # Summary statistics
        st.header("📋 Summary Statistics")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Readings", len(df_filtered))
        with col2:
            st.metric(f"Min Temp ({temp_unit})", f"{df_filtered[temp_col].min():.2f}")
        with col3:
            st.metric(f"Max Temp ({temp_unit})", f"{df_filtered[temp_col].max():.2f}")
        with col4:
            st.metric(f"Avg Temp ({temp_unit})", f"{df_filtered[temp_col].mean():.2f}")

        # Show temperature range info
        st.subheader("🌡️ Temperature Range Information")
        if device_type == "Freezer":
            st.info(
                "❄️ **Freezer Temperature Guidelines**: Safe range is typically -18°C to -23°C (0°F to -10°F)"
            )
        else:
            st.info(
                "🥛 **Fridge Temperature Guidelines**: Safe range is typically 1°C to 4°C (34°F to 40°F)"
            )

            # Generate PDF report
        st.header("📄 Generate PDF Report for VFC REPORTING")

        # Show time selection info
        st.info(
            f"📅 **Report Time Points**: The PDF will include temperature readings closest to 7:02 AM and 5:02 PM for each day in {selected_month}. The report will start from the 1st of the month and include all days, with 'No Data' for days without readings."
        )

        if st.button("Generate PDF Report", type="primary"):
            with st.spinner("Generating PDF report..."):
                try:
                    # Prepare report data (based on freezer.py logic)
                    report_rows = []

                    # Get the year and month from the selected month
                    selected_year = df_filtered["Datetime"].dt.year.iloc[0]
                    selected_month_num = df_filtered["Datetime"].dt.month.iloc[0]

                    # Create a complete month range (1st to last day of month)
                    from datetime import date as date_class

                    start_date = date_class(selected_year, selected_month_num, 1)

                    # Get the last day of the month
                    if selected_month_num == 12:
                        end_date = date_class(selected_year + 1, 1, 1) - pd.Timedelta(
                            days=1
                        )
                    else:
                        end_date = date_class(
                            selected_year, selected_month_num + 1, 1
                        ) - pd.Timedelta(days=1)

                    # Generate all dates in the month
                    all_dates = pd.date_range(
                        start=start_date, end=end_date, freq="D"
                    ).date

                    st.info(
                        f"📅 **PDF will include all days from {start_date.strftime('%B %d, %Y')} to {end_date.strftime('%B %d, %Y')}"
                    )

                    for date in all_dates:
                        # Check if we have data for this date
                        day_data = df_filtered[df_filtered["Datetime"].dt.date == date]

                        # Find closest to 7:02 AM and 5:02 PM
                        target_times = [
                            datetime.combine(
                                date, datetime.strptime("07:02:00", "%H:%M:%S").time()
                            ),
                            datetime.combine(
                                date, datetime.strptime("17:02:00", "%H:%M:%S").time()
                            ),
                        ]

                        for target_time in target_times:
                            # Find the closest reading to the target time from all available readings
                            if not day_data.empty:
                                closest_row = day_data.iloc[
                                    (day_data["Datetime"] - target_time)
                                    .abs()
                                    .argsort()[:1]
                                ]

                                if not closest_row.empty:
                                    current_temp = round(
                                        closest_row[temp_col].values[0], 2
                                    )
                                    time_str = (
                                        closest_row["Datetime"]
                                        .dt.strftime("%H:%M")
                                        .values[0]
                                    )

                                    # Define 12h window for min/max calculation
                                    if target_time.hour < 12:
                                        day_window_start = target_time.replace(
                                            hour=0, minute=0
                                        )
                                        day_window_end = target_time.replace(
                                            hour=12, minute=0
                                        )
                                    else:
                                        day_window_start = target_time.replace(
                                            hour=12, minute=0
                                        )
                                        day_window_end = target_time.replace(
                                            hour=23, minute=59
                                        )

                                    day_window_data = day_data[
                                        (day_data["Datetime"] >= day_window_start)
                                        & (day_data["Datetime"] <= day_window_end)
                                    ]

                                    if not day_window_data.empty:
                                        min_temp = round(
                                            day_window_data[temp_col].min(), 2
                                        )
                                        max_temp = round(
                                            day_window_data[temp_col].max(), 2
                                        )
                                    else:
                                        min_temp = max_temp = current_temp

                                    report_rows.append(
                                        [
                                            str(date),
                                            time_str,
                                            current_temp,
                                            min_temp,
                                            max_temp,
                                        ]
                                    )
                            else:
                                # No data for this date - add placeholder row
                                report_rows.append(
                                    [
                                        str(date),
                                        "No Data",
                                        "N/A",
                                        "N/A",
                                        "N/A",
                                    ]
                                )

                    # Generate PDF
                    doc = fitz.open()
                    page = doc.new_page()

                    # Title
                    title = f"{selected_month} {device_type} Temperature Summary"
                    page.insert_text(
                        (50, 50), title, fontsize=14, fontname="helv", fill=(0, 0, 0)
                    )

                    # Table headers
                    headers = [
                        "Date",
                        "Time",
                        f"Current Temp ({temp_unit})",
                        f"12h Min Temp ({temp_unit})",
                        f"12h Max Temp ({temp_unit})",
                    ]
                    y = 80

                    # Adjust table to fit 8.5x11 paper (612pt width)
                    left_margin = 40
                    col_width = (
                        105  # 5 columns * 105 = 525, plus margin = 565pt (7.85in)
                    )
                    for i, header in enumerate(headers):
                        page.insert_text(
                            (left_margin + i * col_width, y),
                            header,
                            fontsize=10,
                            fontname="helv",
                            fill=(0, 0, 0),
                        )

                    # Table rows
                    y += 20
                    for row in report_rows:
                        for i, cell in enumerate(row):
                            page.insert_text(
                                (left_margin + i * col_width, y),
                                str(cell),
                                fontsize=10,
                                fontname="helv",
                                fill=(0, 0, 0),
                            )
                        y += 15
                        if y > 800:
                            page = doc.new_page()
                            y = 50

                            # Save PDF to bytes
                    pdf_bytes = doc.write()
                    doc.close()

                    # Create download button
                    st.success("PDF report generated successfully!")
                    st.download_button(
                        label="📥 Download PDF Report",
                        data=pdf_bytes,
                        file_name=f"{selected_month.replace(' ', '_')}_{device_type}_Temperature_Summary.pdf",
                        mime="application/pdf",
                    )

                except Exception as e:
                    st.error(f"Error generating PDF: {str(e)}")

                # Data visualization
        st.header("📊 Temperature Trends")

        # Daily temperature plot
        daily_stats = (
            df_filtered.groupby(df_filtered["Datetime"].dt.date)
            .agg({temp_col: ["min", "max", "mean"]})
            .round(2)
        )
        daily_stats.columns = ["Min", "Max", "Average"]
        daily_stats.index.name = "Date"

        st.line_chart(daily_stats)

        # Temperature distribution
        st.subheader("Temperature Distribution")
        st.bar_chart(df_filtered[temp_col].value_counts().sort_index())

        # Show both unit values for comparison
        st.subheader("🔄 Unit Comparison")
        comparison_df = df_filtered[["Date", "Time", "Readings(F)", "Temp_C"]].head(10)
        comparison_df.columns = ["Date", "Time", "Temperature (°F)", "Temperature (°C)"]
        st.dataframe(comparison_df, use_container_width=True)

    except Exception as e:
        st.error(f"Error processing file: {str(e)}")
        st.info(
            "Please make sure your CSV file has the correct format with temperature data."
        )

else:
    st.info("👆 Please upload a CSV file to get started.")

    # Show expected format
    st.header("📋 Expected CSV Format")
    st.markdown(
        """
    Your CSV file should have the following structure:
    - **Skip first 2 rows** (header information)
    - **Columns**: Index, Date, Time, Readings(F)
    - **Date format**: MM/DD/YYYY or similar
    - **Time format**: HH:MM:SS
    - **Temperature**: Fahrenheit values
    
    **Required Format**:
    ```
    Row 1: [Header info - will be skipped]
    Row 2: [Header info - will be skipped]
    Row 3: Index,Date,Time,Readings(F)
    Row 4: 1,01/01/2025,07:02:00,32.5
    Row 5: 2,01/01/2025,07:03:00,32.6
    ```
    
    **Supported Devices**: Both fridge and freezer temperature data can be analyzed.
    
    **Validation**: The app will automatically check your file structure and show helpful error messages if the format is incorrect.
    """
    )

# Footer
st.markdown("---")
st.markdown("Built with ❄️ Streamlit | Fridge & Freezer Temperature Monitoring System")
