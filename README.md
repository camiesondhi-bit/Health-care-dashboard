# Healthcare Analytics Dashboard

A Streamlit dashboard for analyzing patient data: age distribution, disease
distribution, BMI analysis, blood pressure analysis, and gender analysis.

> **Note:** This tool is for aggregate data exploration and educational/analytical
> purposes only. It does not provide medical advice, diagnoses, or clinical
> recommendations, and should not replace professional clinical judgment.
> If you're working with real patient data, make sure you handle it in line
> with your organization's privacy and compliance requirements (e.g. HIPAA)
> before uploading it anywhere.

## Setup (VS Code / local machine)

1. **Unzip** this folder and open it in VS Code.

2. **Create a virtual environment**:
   - Mac/Linux:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```
   - Windows:
     ```bash
     python -m venv venv
     venv\Scripts\activate
     ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app**:
   ```bash
   streamlit run app.py
   ```
   Opens automatically at `http://localhost:8501`.

## Using the Dashboard

- On first launch, the dashboard shows **synthetic sample data** so you can
  explore it immediately.
- Use the **sidebar** to upload your own CSV file.
- Map your CSV's actual column names to Age, Gender, and Disease/Diagnosis.
- For BMI, choose whether you have a direct BMI column, Height & Weight
  columns (BMI is calculated automatically), or no BMI data at all.
- For blood pressure, toggle it on/off and map Systolic/Diastolic columns.
- Use the **Gender**, **Age range**, and **Disease** filters to narrow the
  data shown across all tabs.

## Expected CSV Format

Any column names work (you map them in the sidebar), but a typical file looks like:

| Patient ID | Age | Gender | Height (cm) | Weight (kg) | BMI  | Systolic BP | Diastolic BP | Disease      |
|------------|-----|--------|--------------|-------------|------|-------------|---------------|--------------|
| P-1001     | 45  | Male   | 172          | 78          | 26.4 | 128         | 84            | Hypertension |

A ready-to-use `sample_patient_data.csv` (fully synthetic) is included — try uploading it.

## Features

- **KPI Cards** — total patients, average age, average BMI, most common
  diagnosis, % with no diagnosis recorded.
- **Age Distribution** — histogram, age-group pie chart, age by gender box plot.
- **Disease Distribution** — bar chart, pie chart, and disease breakdown by age group.
- **BMI Analysis** — histogram, BMI category split (Underweight/Normal/Overweight/Obese),
  and BMI category by gender.
- **Blood Pressure Analysis** — systolic vs. diastolic scatter plot, BP category
  split (Normal/Elevated/Hypertension Stage 1/Stage 2), and BP category by age group.
  Categories follow standard reference thresholds and are for general
  reference only, not a diagnosis.
- **Gender Analysis** — gender distribution, average age/BMI by gender, disease
  distribution by gender.
- **Data Explorer** — filtered data table with CSV download.

All charts are built with Plotly for interactivity (zoom, hover, pan).
