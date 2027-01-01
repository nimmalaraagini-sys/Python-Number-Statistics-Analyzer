
import re
from io import BytesIO
from collections import Counter
from datetime import datetime

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="StatIQ | Python Number & Statistics Analyzer",
    page_icon="📊",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #f4f7fb;
    }

    [data-testid="stSidebar"] {
        background-color: #10243a;
    }

    [data-testid="stSidebar"] * {
        color: white;
    }

    .main-title {
        color: #10243a;
        font-size: 42px;
        font-weight: 800;
        margin-bottom: 0;
    }

    .subtitle {
        color: #526579;
        font-size: 17px;
        margin-top: 5px;
    }

    .section-title {
        color: #10243a;
        font-size: 25px;
        font-weight: 700;
    }

    .info-card {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #e3eaf2;
        margin-bottom: 12px;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #e3eaf2;
    }

    .footer {
        text-align: center;
        color: #7b8794;
        padding: 20px;
        font-size: 13px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def parse_manual_numbers(text):
    """Convert comma, semicolon, space or newline separated values."""

    if not text.strip():
        return []

    values = re.split(r"[,;\s]+", text.strip())

    numbers = []

    for value in values:
        if value:
            try:
                numbers.append(float(value))
            except ValueError:
                raise ValueError(
                    f"Invalid value found: {value}"
                )

    return numbers


def calculate_statistics(numbers):
    """Calculate descriptive statistics."""

    data = np.array(numbers, dtype=float)

    if len(data) == 0:
        raise ValueError("Please enter at least one number.")

    if not np.all(np.isfinite(data)):
        raise ValueError("Please enter only finite numeric values.")

    frequency = Counter(data)
    highest_frequency = max(frequency.values())

    modes = [
        value for value, count in frequency.items()
        if count == highest_frequency
    ]

    if highest_frequency == 1:
        mode_text = "No mode"
    else:
        mode_text = ", ".join(
            str(round(value, 4)) for value in sorted(modes)
        )

    q1 = np.percentile(data, 25)
    median = np.median(data)
    q3 = np.percentile(data, 75)

    results = {
        "Count": len(data),
        "Sum": np.sum(data),
        "Mean": np.mean(data),
        "Median": median,
        "Mode": mode_text,
        "Minimum": np.min(data),
        "Maximum": np.max(data),
        "Range": np.max(data) - np.min(data),
        "Population Variance": np.var(data, ddof=0),
        "Population Standard Deviation": np.std(data, ddof=0),
        "Sample Variance": np.var(data, ddof=1) if len(data) > 1 else None,
        "Sample Standard Deviation": np.std(data, ddof=1) if len(data) > 1 else None,
        "Q1": q1,
        "Q2": median,
        "Q3": q3,
        "IQR": q3 - q1
    }

    return results


def format_value(value):
    """Format values safely for display and reports."""

    if value is None:
        return "Not available"

    if isinstance(value, (float, np.floating)):
        return f"{value:.4f}"

    if isinstance(value, (int, np.integer)):
        return str(value)

    return str(value)


# --------------------------------------------------
# PDF REPORT GENERATOR
# --------------------------------------------------

def create_pdf_report(results, numbers):
    """Generate a downloadable PDF statistics report."""

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#10243a"),
        alignment=TA_CENTER,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#526579"),
        alignment=TA_CENTER,
        spaceAfter=18
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#10243a"),
        spaceBefore=14,
        spaceAfter=8
    )

    story = []

    story.append(Paragraph("StatIQ", title_style))
    story.append(
        Paragraph(
            "Python Number &amp; Statistics Analyzer",
            subtitle_style
        )
    )

    story.append(
        Paragraph(
            f"Report generated: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph("Statistical Summary", heading_style)
    )

    table_data = [
        ["Statistic", "Calculated Value"]
    ]

    for key, value in results.items():
        table_data.append([
            str(key),
            format_value(value)
        ])

    statistics_table = Table(
        table_data,
        colWidths=[245, 245],
        repeatRows=1
    )

    statistics_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#10243a")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d5deea")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#f0f4f8")
            ]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
        ])
    )

    story.append(statistics_table)

    story.append(
        Paragraph("Input Data", heading_style)
    )

    numbers_text = ", ".join(
        format_value(float(number)) for number in numbers
    )

    # Keep the input-data section readable for large datasets.
    if len(numbers_text) > 5000:
        numbers_text = numbers_text[:5000] + " ... (truncated)"

    story.append(
        Paragraph(
            numbers_text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"),
            styles["BodyText"]
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Generated using StatIQ – Python Number &amp; Statistics Analyzer",
            subtitle_style
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# --------------------------------------------------
# VISUALIZATION FUNCTIONS
# --------------------------------------------------

def display_visualizations(numbers, scatter_data=None):

    data = np.array(numbers, dtype=float)

    st.markdown(
        '<p class="section-title">Data Visualizations</p>',
        unsafe_allow_html=True
    )

    tab1, tab2, tab3 = st.tabs([
        "Distribution Charts",
        "Relationship & Density",
        "Frequency Analysis"
    ])

    with tab1:

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Histogram")

            fig, ax = plt.subplots()
            ax.hist(data, bins="auto", edgecolor="black")
            ax.set_title("Histogram")
            ax.set_xlabel("Values")
            ax.set_ylabel("Frequency")
            ax.grid(alpha=0.2)

            st.pyplot(fig)
            plt.close(fig)

        with col2:
            st.subheader("Box Plot")

            fig, ax = plt.subplots()
            ax.boxplot(data, patch_artist=True)
            ax.set_title("Box Plot")
            ax.set_ylabel("Values")
            ax.grid(alpha=0.2)

            st.pyplot(fig)
            plt.close(fig)

    with tab2:

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Scatter Plot")

            if scatter_data is not None:
                x_values = scatter_data["x"]
                y_values = scatter_data["y"]

                fig, ax = plt.subplots()
                ax.scatter(x_values, y_values, alpha=0.7)
                ax.set_title("Scatter Plot")
                ax.set_xlabel(scatter_data["x_name"])
                ax.set_ylabel(scatter_data["y_name"])
                ax.grid(alpha=0.2)

                st.pyplot(fig)
                plt.close(fig)

            else:
                st.info(
                    "Upload a CSV file containing at least two numeric "
                    "columns to view the scatter plot."
                )

        with col2:
            st.subheader("Density Plot")

            fig, ax = plt.subplots()

            if len(data) > 1 and np.std(data) > 0:
                sample = data[:2000]

                try:
                    from scipy.stats import gaussian_kde

                    density = gaussian_kde(sample)

                    x_range = np.linspace(
                        np.min(sample),
                        np.max(sample),
                        200
                    )

                    ax.plot(
                        x_range,
                        density(x_range)
                    )

                    ax.fill_between(
                        x_range,
                        density(x_range),
                        alpha=0.2
                    )

                except Exception:
                    ax.hist(
                        sample,
                        bins="auto",
                        density=True,
                        alpha=0.7
                    )

            else:
                ax.hist(data, bins="auto", density=True)

            ax.set_title("Density Plot")
            ax.set_xlabel("Values")
            ax.set_ylabel("Density")
            ax.grid(alpha=0.2)

            st.pyplot(fig)
            plt.close(fig)

    with tab3:

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Frequency Distribution")

            frequency = Counter(data)
            sorted_values = sorted(frequency.keys())
            counts = [frequency[value] for value in sorted_values]

            fig, ax = plt.subplots()

            ax.bar(
                [str(value) for value in sorted_values],
                counts,
                edgecolor="black"
            )

            ax.set_title("Frequency Distribution")
            ax.set_xlabel("Values")
            ax.set_ylabel("Frequency")
            ax.tick_params(axis="x", rotation=45)
            ax.grid(axis="y", alpha=0.2)

            st.pyplot(fig)
            plt.close(fig)

        with col2:
            st.subheader("Cumulative Frequency Curve")

            sorted_data = np.sort(data)
            cumulative = np.arange(1, len(sorted_data) + 1)

            fig, ax = plt.subplots()

            ax.plot(
                sorted_data,
                cumulative,
                marker="."
            )

            ax.set_title("Cumulative Frequency Curve")
            ax.set_xlabel("Values")
            ax.set_ylabel("Cumulative Frequency")
            ax.grid(alpha=0.2)

            st.pyplot(fig)
            plt.close(fig)


# --------------------------------------------------
# STATISTICS DISPLAY
# --------------------------------------------------

def display_statistics(numbers, scatter_data=None):

    if len(numbers) == 0:
        st.warning("No data available.")
        return

    if len(numbers) == 1:
        st.info(
            "Only one value is available. Sample variance and sample "
            "standard deviation cannot be calculated."
        )

    results = calculate_statistics(numbers)

    st.markdown(
        '<p class="section-title">Statistical Results</p>',
        unsafe_allow_html=True
    )

    metric_columns = st.columns(4)

    main_metrics = [
        ("Count", results["Count"]),
        ("Mean", results["Mean"]),
        ("Median", results["Median"]),
        ("Mode", results["Mode"])
    ]

    for column, (label, value) in zip(metric_columns, main_metrics):
        column.metric(label, format_value(value))

    metric_columns = st.columns(4)

    other_metrics = [
        ("Minimum", results["Minimum"]),
        ("Maximum", results["Maximum"]),
        ("Range", results["Range"]),
        ("IQR", results["IQR"])
    ]

    for column, (label, value) in zip(metric_columns, other_metrics):
        column.metric(label, format_value(value))

    st.subheader("Complete Statistics Table")

    results_df = pd.DataFrame({
        "Statistic": list(results.keys()),
        "Value": [format_value(value) for value in results.values()]
    })

    st.dataframe(
        results_df,
        use_container_width=True,
        hide_index=True
    )

    # CSV DOWNLOAD
    csv_data = results_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download CSV Report",
        data=csv_data,
        file_name="statiq_statistics_report.csv",
        mime="text/csv",
        use_container_width=True
    )

    # PDF DOWNLOAD
    pdf_data = create_pdf_report(results, numbers)

    st.download_button(
        label="📄 Download PDF Report",
        data=pdf_data,
        file_name="statiq_statistics_report.pdf",
        mime="application/pdf",
        use_container_width=True
    )

    st.divider()

    display_visualizations(
        numbers,
        scatter_data=scatter_data
    )


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("📊 StatIQ")

st.sidebar.caption(
    "Python Number & Statistics Analyzer"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Number Analyzer",
        "Statistics Calculator"
    ]
)

st.sidebar.divider()

st.sidebar.markdown(
    "**Technologies Used**"
)

st.sidebar.write("🐍 Python")
st.sidebar.write("📊 Streamlit")
st.sidebar.write("🔢 NumPy")
st.sidebar.write("🐼 Pandas")
st.sidebar.write("📈 Matplotlib")
st.sidebar.write("📄 ReportLab")


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.markdown(
        '<p class="main-title">StatIQ</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">Python Number & Statistics Analyzer</p>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("### Welcome to StatIQ! 👋")

    st.write(
        """
        StatIQ is a Python-based data analysis web application.

        It helps users analyze numerical datasets, calculate important
        statistical measures and understand data through visualizations.
        """
    )

    st.markdown("### What can you do with StatIQ?")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="info-card">
            <h4>🔢 Number Analyzer</h4>
            <p>Analyze numbers entered manually or uploaded through CSV files.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="info-card">
            <h4>📈 Data Visualization</h4>
            <p>Explore data using histograms, box plots, scatter plots and more.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="info-card">
            <h4>📄 PDF Reports</h4>
            <p>Download your calculated statistical results as a PDF report.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="info-card">
            <h4>📊 Statistics Calculator</h4>
            <p>Calculate mean, median, mode, variance and standard deviation.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="info-card">
            <h4>📁 CSV Analysis</h4>
            <p>Upload datasets and select numeric columns for analysis.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="info-card">
            <h4>⬇️ CSV Reports</h4>
            <p>Export your statistical results as downloadable CSV files.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### Statistical Measures")

    st.write(
        """
        - Mean
        - Median
        - Mode
        - Population Variance
        - Population Standard Deviation
        - Sample Variance
        - Sample Standard Deviation
        - Minimum and Maximum
        - Range
        - Quartiles and Interquartile Range
        """
    )

    st.info(
        "Select Number Analyzer or Statistics Calculator from the sidebar "
        "to get started."
    )


# --------------------------------------------------
# NUMBER ANALYZER
# --------------------------------------------------

elif page == "Number Analyzer":

    st.markdown(
        '<p class="main-title">Number Analyzer</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">Enter numbers or upload a CSV dataset.</p>',
        unsafe_allow_html=True
    )

    input_method = st.radio(
        "Choose your input method",
        ["Manual Input", "CSV Upload"],
        horizontal=True
    )

    numbers = []
    scatter_data = None

    if input_method == "Manual Input":

        st.subheader("Enter Your Numbers")

        manual_input = st.text_area(
            "Enter numbers separated by commas, spaces, semicolons or new lines:",
            placeholder="Example: 10, 20, 30, 40, 50",
            height=150
        )

        if st.button(
            "Analyze Numbers",
            type="primary",
            use_container_width=True
        ):

            try:
                numbers = parse_manual_numbers(manual_input)

                if len(numbers) == 0:
                    st.warning("Please enter some numbers.")
                else:
                    st.session_state["analyzed_numbers"] = numbers
                    st.session_state["analyzed_scatter"] = None

            except ValueError as error:
                st.error(str(error))

        if "analyzed_numbers" in st.session_state:
            numbers = st.session_state["analyzed_numbers"]
            scatter_data = st.session_state.get("analyzed_scatter")

    else:

        st.subheader("Upload CSV Dataset")

        uploaded_file = st.file_uploader(
            "Choose a CSV file",
            type=["csv"]
        )

        if uploaded_file is not None:

            try:
                df = pd.read_csv(uploaded_file)

                st.success("CSV file uploaded successfully!")

                st.subheader("Dataset Preview")

                st.dataframe(
                    df.head(10),
                    use_container_width=True
                )

                numeric_columns = df.select_dtypes(
                    include=np.number
                ).columns.tolist()

                if not numeric_columns:
                    st.error(
                        "No numeric columns found in this CSV file."
                    )

                else:

                    selected_column = st.selectbox(
                        "Select the numeric column to analyze:",
                        numeric_columns
                    )

                    numbers = (
                        pd.to_numeric(
                            df[selected_column],
                            errors="coerce"
                        )
                        .dropna()
                        .tolist()
                    )

                    if len(numeric_columns) >= 2:

                        st.subheader("Scatter Plot Configuration")

                        x_column = st.selectbox(
                            "Select X-axis column",
                            numeric_columns,
                            key="scatter_x"
                        )

                        y_column = st.selectbox(
                            "Select Y-axis column",
                            numeric_columns,
                            index=1,
                            key="scatter_y"
                        )

                        scatter_df = df[
                            [x_column, y_column]
                        ].apply(
                            pd.to_numeric,
                            errors="coerce"
                        ).dropna()

                        if not scatter_df.empty:
                            scatter_data = {
                                "x": scatter_df[x_column].tolist(),
                                "y": scatter_df[y_column].tolist(),
                                "x_name": x_column,
                                "y_name": y_column
                            }

                    st.write(
                        f"Selected column: **{selected_column}**"
                    )

                    st.write(
                        f"Valid numeric values: **{len(numbers)}**"
                    )

                    if st.button(
                        "Analyze CSV Data",
                        type="primary",
                        use_container_width=True
                    ):

                        if len(numbers) == 0:
                            st.warning(
                                "The selected column has no valid numbers."
                            )
                        else:
                            st.session_state["analyzed_numbers"] = numbers
                            st.session_state["analyzed_scatter"] = scatter_data

                if "analyzed_numbers" in st.session_state:
                    if st.button("Clear Previous Analysis"):
                        del st.session_state["analyzed_numbers"]
                        if "analyzed_scatter" in st.session_state:
                            del st.session_state["analyzed_scatter"]
                        st.rerun()

            except Exception as error:
                st.error(f"Unable to read CSV file: {error}")

            if "analyzed_numbers" in st.session_state:
                numbers = st.session_state["analyzed_numbers"]
                scatter_data = st.session_state.get("analyzed_scatter")

    if numbers:
        st.divider()
        display_statistics(numbers, scatter_data)


# --------------------------------------------------
# STATISTICS CALCULATOR
# --------------------------------------------------

elif page == "Statistics Calculator":

    st.markdown(
        '<p class="main-title">Statistics Calculator</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">Calculate statistical measures from your dataset.</p>',
        unsafe_allow_html=True
    )

    st.write(
        """
        Enter numerical values below to calculate descriptive statistics
        and generate visual reports.
        """
    )

    calculator_input = st.text_area(
        "Enter numerical values:",
        placeholder="Example: 12, 15, 18, 20, 25, 30",
        height=150
    )

    if st.button(
        "Calculate Statistics",
        type="primary",
        use_container_width=True
    ):

        try:
            calculator_numbers = parse_manual_numbers(
                calculator_input
            )

            if len(calculator_numbers) == 0:
                st.warning("Please enter at least one number.")
            else:
                st.session_state["calculator_numbers"] = calculator_numbers

        except ValueError as error:
            st.error(str(error))

    if "calculator_numbers" in st.session_state:

        st.divider()

        display_statistics(
            st.session_state["calculator_numbers"]
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("---")

st.markdown(
    '<p class="footer">StatIQ | Python Number & Statistics Analyzer</p>',
    unsafe_allow_html=True
)
