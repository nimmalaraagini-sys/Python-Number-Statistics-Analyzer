
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import re
from collections import Counter

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="StatIQ | Data Analytics",
    page_icon="📊",
    layout="wide"
)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #F4F7FB;
}

[data-testid="stSidebar"] {
    background-color: #14213D;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.main-title {
    font-size: 36px;
    font-weight: 800;
    color: #14213D;
}

.subtitle {
    color: #64748B;
    font-size: 16px;
    margin-bottom: 25px;
}

.metric-card {
    background-color: white;
    padding: 18px;
    border-radius: 13px;
    border: 1px solid #E2E8F0;
    margin-bottom: 12px;
}

.metric-label {
    color: #64748B;
    font-size: 14px;
}

.metric-value {
    color: #14213D;
    font-size: 25px;
    font-weight: 750;
    overflow-wrap: anywhere;
}

div.stButton > button {
    background-color: #2563EB;
    color: white;
    border-radius: 9px;
    border: none;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def metric_card(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def calculate_statistics(numbers):

    data = np.asarray(numbers, dtype=float)
    n = len(data)

    mean = np.mean(data)
    median = np.median(data)

    frequency = Counter(data.tolist())
    max_frequency = max(frequency.values())

    if max_frequency == 1:
        mode = "No mode"
    else:
        modes = [
            value for value, count in frequency.items()
            if count == max_frequency
        ]
        mode = ", ".join(f"{value:g}" for value in modes)

    population_variance = np.var(data, ddof=0)
    population_std = np.std(data, ddof=0)

    if n > 1:
        sample_variance = np.var(data, ddof=1)
        sample_std = np.std(data, ddof=1)
    else:
        sample_variance = None
        sample_std = None

    q1 = np.percentile(data, 25)
    q2 = np.percentile(data, 50)
    q3 = np.percentile(data, 75)

    return {
        "Total Values": n,
        "Mean": mean,
        "Median": median,
        "Mode": mode,
        "Population Variance": population_variance,
        "Population Standard Deviation": population_std,
        "Sample Variance": sample_variance,
        "Sample Standard Deviation": sample_std,
        "Minimum": np.min(data),
        "Maximum": np.max(data),
        "Range": np.max(data) - np.min(data),
        "Q1": q1,
        "Q2": q2,
        "Q3": q3,
        "IQR": q3 - q1
    }


# ==========================================
# DATA VISUALIZATION
# ==========================================

def display_visualizations(numbers, scatter_data=None):

    data = np.asarray(numbers, dtype=float)

    st.divider()
    st.header("📊 Data Visualization")

    st.write(
        "Explore your dataset using different statistical charts."
    )

    # --------------------------------------
    # 1. HISTOGRAM
    # --------------------------------------

    st.subheader("1. Histogram")

    fig, ax = plt.subplots(figsize=(9, 4))

    ax.hist(
        data,
        bins="auto",
        edgecolor="black",
        alpha=0.8
    )

    ax.set_title("Distribution of Values")
    ax.set_xlabel("Values")
    ax.set_ylabel("Frequency")
    ax.grid(axis="y", alpha=0.2)

    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "A histogram groups numerical values into intervals "
        "and shows how frequently values occur."
    )

    # --------------------------------------
    # 2. BOX PLOT
    # --------------------------------------

    st.subheader("2. Box Plot")

    fig, ax = plt.subplots(figsize=(9, 4))

    ax.boxplot(
        data,
        vert=False,
        patch_artist=True
    )

    ax.set_title("Box Plot - Data Spread")
    ax.set_xlabel("Values")
    ax.grid(axis="x", alpha=0.2)

    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "A box plot displays quartiles, median, spread "
        "and possible outliers."
    )

    # --------------------------------------
    # 3. FREQUENCY DISTRIBUTION
    # --------------------------------------

    st.subheader("3. Frequency Distribution")

    if len(np.unique(data)) <= 30:

        freq = pd.Series(data).value_counts().sort_index()

        fig, ax = plt.subplots(figsize=(9, 4))

        ax.bar(
            [str(x) for x in freq.index],
            freq.values,
            edgecolor="black"
        )

        ax.set_xlabel("Values")
        ax.set_ylabel("Frequency")
        ax.set_title("Frequency of Individual Values")

    else:

        counts, bin_edges = np.histogram(
            data,
            bins="auto"
        )

        labels = [
            f"{bin_edges[i]:.2f} - {bin_edges[i + 1]:.2f}"
            for i in range(len(counts))
        ]

        fig, ax = plt.subplots(figsize=(9, 4))

        ax.bar(
            labels,
            counts,
            edgecolor="black"
        )

        ax.set_xlabel("Value Intervals")
        ax.set_ylabel("Frequency")
        ax.set_title("Grouped Frequency Distribution")

        ax.tick_params(axis="x", rotation=45)

    ax.grid(axis="y", alpha=0.2)
    fig.tight_layout()

    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "This chart shows the number of occurrences of values "
        "or value intervals."
    )

    # --------------------------------------
    # 4. SCATTER PLOT
    # --------------------------------------

    st.subheader("4. Scatter Plot")

    if scatter_data is not None:

        x_values, y_values, x_name, y_name = scatter_data

        fig, ax = plt.subplots(figsize=(9, 4))

        ax.scatter(
            x_values,
            y_values,
            alpha=0.6
        )

        ax.set_xlabel(x_name)
        ax.set_ylabel(y_name)
        ax.set_title("Relationship Between Two Variables")
        ax.grid(alpha=0.2)

        st.pyplot(fig)
        plt.close(fig)

        if len(x_values) >= 2 and np.std(x_values) > 0 and np.std(y_values) > 0:

            correlation = np.corrcoef(
                x_values,
                y_values
            )[0, 1]

            st.metric(
                "Pearson Correlation",
                f"{correlation:.4f}"
            )

    else:

        st.info(
            "Scatter Plot requires two numerical columns. "
            "Upload a CSV file containing at least two numeric columns "
            "to use this chart."
        )

    st.caption(
        "A scatter plot helps explore the relationship between "
        "two numerical variables."
    )

    # --------------------------------------
    # 5. DENSITY PLOT
    # --------------------------------------

    st.subheader("5. Density Plot")

    fig, ax = plt.subplots(figsize=(9, 4))

    if len(data) == 1 or np.std(data) == 0:

        ax.axvline(
            data[0],
            label="Single value / constant data"
        )

        ax.set_ylabel("Density")
        ax.set_title("Density Plot")
        ax.legend()

    else:

        sample = data

        # Limit calculation work for very large datasets
        if len(sample) > 2000:
            rng = np.random.default_rng(42)
            sample = rng.choice(
                sample,
                size=2000,
                replace=False
            )

        spread = np.std(sample, ddof=1)

        bandwidth = 1.06 * spread * (len(sample) ** (-1 / 5))

        if bandwidth <= 0:
            bandwidth = spread / 10

        x_grid = np.linspace(
            np.min(data) - spread,
            np.max(data) + spread,
            250
        )

        density = np.zeros(len(x_grid))

        # Gaussian Kernel Density Estimation
        for value in sample:
            density += np.exp(
                -0.5 * ((x_grid - value) / bandwidth) ** 2
            )

        density /= (
            len(sample) * bandwidth * np.sqrt(2 * np.pi)
        )

        ax.plot(
            x_grid,
            density,
            linewidth=2,
            label="Estimated density"
        )

        ax.fill_between(
            x_grid,
            density,
            alpha=0.2
        )

        ax.set_ylabel("Density")
        ax.set_title("Estimated Data Density")
        ax.legend()

    ax.set_xlabel("Values")
    ax.grid(alpha=0.2)

    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "A density plot provides a smoothed view of the "
        "distribution of numerical values."
    )

    # --------------------------------------
    # 6. CUMULATIVE FREQUENCY
    # --------------------------------------

    st.subheader("6. Cumulative Frequency Curve")

    sorted_data = np.sort(data)

    cumulative_frequency = np.arange(
        1,
        len(sorted_data) + 1
    )

    cumulative_percentage = (
        cumulative_frequency / len(sorted_data)
    ) * 100

    fig, ax = plt.subplots(figsize=(9, 4))

    ax.plot(
        sorted_data,
        cumulative_percentage,
        marker=".",
        linewidth=2
    )

    ax.set_title("Cumulative Frequency Curve")
    ax.set_xlabel("Values")
    ax.set_ylabel("Cumulative Percentage (%)")
    ax.set_ylim(0, 105)
    ax.grid(alpha=0.3)

    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "This curve shows the percentage of observations "
        "that are less than or equal to each value."
    )


# ==========================================
# DISPLAY STATISTICS
# ==========================================

def display_statistics(numbers, scatter_data=None):

    results = calculate_statistics(numbers)

    st.divider()
    st.header("📊 Statistical Results")

    st.info(
        f"Total valid numbers analyzed: "
        f"{results['Total Values']:,}"
    )

    # Main statistics

    cols = st.columns(3)

    main_metrics = [
        ("Mean", f"{results['Mean']:.4f}"),
        ("Median", f"{results['Median']:.4f}"),
        ("Mode", results["Mode"])
    ]

    for col, (label, value) in zip(cols, main_metrics):
        with col:
            metric_card(label, value)

    # Variance and standard deviation

    st.subheader("📐 Variance & Standard Deviation")

    cols = st.columns(2)

    with cols[0]:
        metric_card(
            "Population Variance",
            f"{results['Population Variance']:.4f}"
        )

    with cols[1]:
        metric_card(
            "Population Standard Deviation",
            f"{results['Population Standard Deviation']:.4f}"
        )

    cols = st.columns(2)

    with cols[0]:
        value = results["Sample Variance"]
        metric_card(
            "Sample Variance",
            f"{value:.4f}" if value is not None else "N/A"
        )

    with cols[1]:
        value = results["Sample Standard Deviation"]
        metric_card(
            "Sample Standard Deviation",
            f"{value:.4f}" if value is not None else "N/A"
        )

    # Additional statistics

    st.subheader("📋 Additional Statistics")

    additional = [
        ("Minimum", results["Minimum"]),
        ("Maximum", results["Maximum"]),
        ("Range", results["Range"]),
        ("Q1", results["Q1"]),
        ("Q2", results["Q2"]),
        ("Q3", results["Q3"]),
        ("IQR", results["IQR"])
    ]

    cols = st.columns(3)

    for index, (label, value) in enumerate(additional):
        with cols[index % 3]:
            metric_card(label, f"{value:.4f}")

    # Visualizations

    display_visualizations(numbers, scatter_data)

    # Download report

    st.divider()
    st.subheader("⬇️ Download Statistics Report")

    result_df = pd.DataFrame(
        list(results.items()),
        columns=["Metric", "Value"]
    )

    csv_data = result_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Results as CSV",
        data=csv_data,
        file_name="statistics_report.csv",
        mime="text/csv"
    )


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.markdown("## 📊 StatIQ")
st.sidebar.caption("NUMBER & STATISTICS ANALYZER")
st.sidebar.divider()

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "🏠 Dashboard",
        "🔢 Number Analyzer",
        "📈 Statistics Calculator"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Built with Python & Streamlit")


# ==========================================
# DASHBOARD
# ==========================================

if page == "🏠 Dashboard":

    st.markdown(
        '<div class="main-title">Welcome to StatIQ 👋</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Your interactive number and data analytics workspace.'
        '</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("🔢 Number Analyzer")

        st.write(
            "Analyze individual numbers and explore "
            "their mathematical properties."
        )

        st.markdown("""
        - Positive, Negative and Zero
        - Even and Odd
        - Digit Count and Sum
        - Reverse Number
        - Palindrome Detection
        - Digit Frequency
        """)

    with col2:

        st.subheader("📈 Statistics Calculator")

        st.write(
            "Analyze datasets using statistical calculations "
            "and six different visualizations."
        )

        st.markdown("""
        - Manual Input and CSV Upload
        - Mean, Median and Mode
        - Variance and Standard Deviation
        - Quartiles and IQR
        - Six Data Visualizations
        - Downloadable Reports
        """)

    st.divider()

    st.subheader("How to Get Started")

    st.info(
        "Choose a tool from the sidebar to begin your analysis."
    )

    st.caption("StatIQ | Analyze • Calculate • Understand")


# ==========================================
# NUMBER ANALYZER
# ==========================================

elif page == "🔢 Number Analyzer":

    st.markdown(
        '<div class="main-title">🔢 Number Analyzer</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Explore the properties of any integer.'
        '</div>',
        unsafe_allow_html=True
    )

    number = st.number_input(
        "Enter an integer",
        value=0,
        step=1,
        format="%d"
    )

    if st.button("Analyze Number", type="primary"):

        number = int(number)
        digits = str(abs(number))

        if number > 0:
            st.success("Positive Number")
        elif number < 0:
            st.warning("Negative Number")
        else:
            st.info("Zero")

        number_type = "Even" if number % 2 == 0 else "Odd"

        digit_count = len(digits)
        digit_sum = sum(int(d) for d in digits)

        even_count = sum(
            int(d) % 2 == 0 for d in digits
        )

        odd_count = digit_count - even_count

        reversed_number = int(digits[::-1])

        if number < 0:
            reversed_number = -reversed_number

        is_palindrome = (
            number >= 0 and number == reversed_number
        )

        st.divider()
        st.subheader("Analysis Results")

        cols = st.columns(3)

        with cols[0]:
            metric_card("Number Type", number_type)

        with cols[1]:
            metric_card("Digit Count", digit_count)

        with cols[2]:
            metric_card("Digit Sum", digit_sum)

        cols = st.columns(3)

        with cols[0]:
            metric_card("Even Digits", even_count)

        with cols[1]:
            metric_card("Odd Digits", odd_count)

        with cols[2]:
            metric_card("Reverse Number", reversed_number)

        if is_palindrome:
            st.success("✔ This is a Palindrome Number.")
        else:
            st.warning("This is not a Palindrome Number.")

        st.subheader("Digit Frequency")

        digit_frequency = Counter(digits)

        frequency_df = pd.DataFrame(
            {
                "Digit": list(digit_frequency.keys()),
                "Frequency": list(digit_frequency.values())
            }
        )

        st.bar_chart(
            frequency_df.set_index("Digit")
        )


# ==========================================
# STATISTICS CALCULATOR
# ==========================================

elif page == "📈 Statistics Calculator":

    st.markdown(
        '<div class="main-title">📈 Statistics Calculator</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Analyze small or large numerical datasets.'
        '</div>',
        unsafe_allow_html=True
    )

    method = st.radio(
        "Select your input method",
        ["Manual Input", "CSV File Upload"],
        horizontal=True
    )

    numbers = None
    scatter_data = None

    # --------------------------------------
    # MANUAL INPUT
    # --------------------------------------

    if method == "Manual Input":

        st.subheader("Enter Your Dataset")

        user_input = st.text_area(
            "Enter numbers separated by commas, spaces or new lines:",
            placeholder="10, 20, 30, 40, 50",
            height=120
        )

        if st.button("Calculate Statistics", type="primary"):

            try:

                if not user_input.strip():
                    st.error("Please enter some numbers.")

                else:

                    values = re.split(
                        r"[,;\s]+",
                        user_input.strip()
                    )

                    numbers = [
                        float(value) for value in values
                    ]

                    if not np.all(np.isfinite(numbers)):
                        raise ValueError

            except ValueError:

                numbers = None

                st.error(
                    "Invalid input. Please enter only valid numbers."
                )

    # --------------------------------------
    # CSV UPLOAD
    # --------------------------------------

    else:

        st.subheader("Upload Your Dataset")

        uploaded_file = st.file_uploader(
            "Choose a CSV file",
            type=["csv"]
        )

        if uploaded_file is not None:

            try:

                df = pd.read_csv(uploaded_file)

                st.write("Dataset Preview")

                st.dataframe(
                    df.head(10),
                    use_container_width=True
                )

                numeric_columns = df.select_dtypes(
                    include=np.number
                ).columns.tolist()

                if not numeric_columns:

                    st.error(
                        "No numeric columns found in this CSV."
                    )

                else:

                    selected_column = st.selectbox(
                        "Select the column for statistical analysis",
                        numeric_columns
                    )

                    scatter_data = None

                    if len(numeric_columns) >= 2:

                        st.write("Scatter Plot Settings")

                        x_column = st.selectbox(
                            "Select X-axis column",
                            numeric_columns,
                            index=0
                        )

                        y_options = [
                            column for column in numeric_columns
                            if column != x_column
                        ]

                        y_column = st.selectbox(
                            "Select Y-axis column",
                            y_options
                        )

                        paired_data = df[
                            [x_column, y_column]
                        ].apply(
                            pd.to_numeric,
                            errors="coerce"
                        )

                        paired_data = paired_data.replace(
                            [np.inf, -np.inf],
                            np.nan
                        ).dropna()

                        if not paired_data.empty:

                            scatter_data = (
                                paired_data[x_column].to_numpy(),
                                paired_data[y_column].to_numpy(),
                                x_column,
                                y_column
                            )

                    if st.button(
                        "Analyze Dataset",
                        type="primary"
                    ):

                        selected_data = pd.to_numeric(
                            df[selected_column],
                            errors="coerce"
                        )

                        selected_data = selected_data.replace(
                            [np.inf, -np.inf],
                            np.nan
                        )

                        numbers = selected_data.dropna().tolist()

                        if not numbers:
                            st.error(
                                "No valid numbers found in this column."
                            )

            except Exception as error:

                st.error(
                    f"Unable to read CSV: {error}"
                )

    # --------------------------------------
    # DISPLAY RESULTS
    # --------------------------------------

    if numbers is not None and len(numbers) > 0:

        display_statistics(
            numbers,
            scatter_data
        )

    elif numbers is not None:

        st.error("Dataset is empty.")
