# Fridge & Freezer Temperature Monitor - Streamlit App

A Streamlit web application for analyzing both fridge and freezer temperature data from CSV files.

## Features

- 📁 **CSV Upload**: Upload temperature CSV files (fridge or freezer)
- 🔍 **Device Selection**: Choose between fridge and freezer data analysis
- 📊 **Data Preview**: View first 5 rows of uploaded data
- 📅 **Month Filtering**: Filter data by specific months
- 🌡️ **Unit Toggle**: Switch between Fahrenheit and Celsius with real-time conversion
- 📈 **Data Visualization**: Charts showing temperature trends
- 📄 **PDF Reports**: Generate and download formatted PDF reports
- 📋 **Statistics**: Summary metrics for selected data
- 🔄 **Unit Comparison**: View both F and C values side by side

## Installation

1. Ensure you have Python 3.13+ installed
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Run the Streamlit app**:
   ```bash
   streamlit run streamlit_app.py
   ```

2. **Open your browser** and navigate to the local URL (usually `http://localhost:8501`)

3. **Upload a CSV file** with the following format:
   - Skip first 2 rows (header information)
   - Columns: Index, Date, Time, Readings(F)
   - Date format: MM/DD/YYYY
   - Time format: HH:MM:SS
   - Temperature: Fahrenheit values

4. **Use the app features**:
   - View data preview
   - Select month to analyze
   - Toggle temperature units
   - Generate PDF reports
   - Download formatted reports

## Expected CSV Format

```
Index,Date,Time,Readings(F)
1,01/01/2025,07:02:00,32.5
2,01/01/2025,07:03:00,32.6
3,01/01/2025,07:04:00,32.4
```

## Dependencies

- `streamlit`: Web application framework
- `pandas`: Data manipulation and analysis
- `pymupdf`: PDF generation

## Notes

- The app automatically skips the first 2 rows of your CSV file
- Temperature conversion between F/C is handled automatically with real-time display
- Device type selection (fridge/freezer) affects temperature guidelines and report titles
- PDF reports include daily temperature summaries at 7:02 AM and 5:02 PM
- Data visualization shows daily min/max/average temperatures
- Unit comparison table shows both Fahrenheit and Celsius values for easy reference
