import pandas as pd
from datetime import datetime, timedelta
import fitz  # PyMuPDF

# Load the CSV file and fix column names
file_path = "MC_FREEZER_21888690_07-Aug-2025_12_47_26_PDT.csv"
df = pd.read_csv(file_path, skiprows=2)
df.columns = ['Index', 'Date', 'Time', 'Readings(F)']

# Convert Date and Time to datetime
df['Datetime'] = pd.to_datetime(df['Date'] + ' ' + df['Time'])

# Filter for May 2025
df_may = df[df['Datetime'].dt.month == 5]

# Convert Fahrenheit to Celsius
df_may['Temp_C'] = (df_may['Readings(F)'] - 32) * 5 / 9

# Prepare report data
report_rows = []
for date in sorted(df_may['Datetime'].dt.date.unique()):
    day_data = df_may[df_may['Datetime'].dt.date == date]

    # Find closest to 7:02 AM and 5:02 PM
    target_times = [datetime.combine(date, datetime.strptime("07:02:00", "%H:%M:%S").time()),
                    datetime.combine(date, datetime.strptime("17:02:00", "%H:%M:%S").time())]

    for target_time in target_times:
        closest_row = day_data.iloc[(day_data['Datetime'] - target_time).abs().argsort()[:1]]

        if not closest_row.empty:
            current_temp = round(closest_row['Temp_C'].values[0], 2)
            time_str = closest_row['Datetime'].dt.strftime("%H:%M").values[0]

            # Define 12h window
            if target_time.hour < 12:
                window_start = target_time.replace(hour=0, minute=0)
                window_end = target_time.replace(hour=12, minute=0)
            else:
                window_start = target_time.replace(hour=12, minute=0)
                window_end = target_time.replace(hour=23, minute=59)

            window_data = day_data[(day_data['Datetime'] >= window_start) & (day_data['Datetime'] <= window_end)]
            min_temp = round(window_data['Temp_C'].min(), 2)
            max_temp = round(window_data['Temp_C'].max(), 2)

            report_rows.append([str(date), time_str, current_temp, min_temp, max_temp])

# Generate PDF
pdf_path = "May_2025_Freezer_Temperature_Summary.pdf"
doc = fitz.open()
page = doc.new_page()

# Title
title = "May 2025 Freezer Temperature Summary"
page.insert_text((50, 50), title, fontsize=14, fontname="helv", fill=(0, 0, 0))

# Table headers
headers = ["Date", "Time", "Current Temp (°C)", "12h Min Temp (°C)", "12h Max Temp (°C)"]
y = 80
for i, header in enumerate(headers):
    page.insert_text((50 + i * 120, y), header, fontsize=10, fontname="helv", fill=(0, 0, 0))

# Table rows
y += 20
for row in report_rows:
    for i, cell in enumerate(row):
        page.insert_text((50 + i * 120, y), str(cell), fontsize=10, fontname="helv", fill=(0, 0, 0))
    y += 15
    if y > 800:
        page = doc.new_page()
        y = 50

# Save PDF
doc.save(pdf_path)
doc.close()

print(f"PDF report generated: {pdf_path}")


