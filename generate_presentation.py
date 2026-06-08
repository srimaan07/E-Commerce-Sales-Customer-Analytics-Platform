import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

def create_presentation(output_path):
    print("Generating presentation.pptx...")
    prs = Presentation()
    
    # Color Palette Definitions
    DARK_BLUE = RGBColor(17, 34, 64)
    TEXT_DARK = RGBColor(31, 41, 55)
    LIGHT_BG = RGBColor(249, 250, 251)
    ACCENT_BLUE = RGBColor(59, 130, 246)
    ACCENT_GREEN = RGBColor(16, 185, 129)
    
    # Helper to add standard slide with dark title and light content
    def add_standard_slide(title_text):
        slide = prs.slides.add_slide(prs.slide_layouts[1]) # Title and Content layout
        
        # Format Slide Title
        title_shape = slide.shapes.title
        title_shape.text = title_text
        title_shape.text_frame.paragraphs[0].font.name = 'Segoe UI'
        title_shape.text_frame.paragraphs[0].font.size = Pt(36)
        title_shape.text_frame.paragraphs[0].font.bold = True
        title_shape.text_frame.paragraphs[0].font.color.rgb = DARK_BLUE
        
        # Get content body shape
        body_shape = slide.placeholders[1]
        tf = body_shape.text_frame
        tf.clear() # Clear default prompt text
        return slide, tf
        
    def add_bullet(tf, text, level=0, bold_prefix=None):
        p = tf.add_paragraph() if tf.paragraphs and tf.paragraphs[0].text else tf.paragraphs[0]
        p.level = level
        p.space_after = Pt(8)
        p.font.name = 'Segoe UI'
        p.font.size = Pt(16 - level * 2)
        
        if bold_prefix:
            run1 = p.add_run()
            run1.text = bold_prefix + " "
            run1.font.bold = True
            run1.font.color.rgb = TEXT_DARK
            
        run2 = p.add_run()
        run2.text = text
        run2.font.color.rgb = TEXT_DARK

    # --- Slide 1: Title Slide ---
    slide_layout = prs.slide_layouts[0] # Title Slide Layout
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    
    title.text = "E-Commerce Sales & Customer Analytics Platform"
    title.text_frame.paragraphs[0].font.name = 'Segoe UI'
    title.text_frame.paragraphs[0].font.bold = True
    title.text_frame.paragraphs[0].font.color.rgb = DARK_BLUE
    title.text_frame.paragraphs[0].font.size = Pt(40)
    
    subtitle.text = "End-to-End Analytics Case Study | Portfolio Project\nPrepared by: Senior Data Analyst"
    subtitle.text_frame.paragraphs[0].font.name = 'Segoe UI'
    subtitle.text_frame.paragraphs[0].font.size = Pt(18)
    subtitle.text_frame.paragraphs[0].font.color.rgb = ACCENT_BLUE

    # --- Slide 2: Project Objectives ---
    _, tf = add_standard_slide("Project Objectives & Business Problem")
    add_bullet(tf, "Develop a production-grade analytics platform tracking transaction-level performance metrics over 4 years (100K+ orders).", bold_prefix="Goal:")
    add_bullet(tf, "Create reliable data pipelines transforming raw transactional tables into optimized analytical storage.", bold_prefix="Data Engineering:")
    add_bullet(tf, "Isolate margin leaks, customer churn indicators, and product performance gaps.", bold_prefix="Business Insights:")
    add_bullet(tf, "Group customers into behavioral personas (RFM) to drive highly targeted marketing strategies.", bold_prefix="Behavioral Segments:")
    add_bullet(tf, "Train time-series forecasting models to project weekly sales and predict seasonal revenue fluctuations.", bold_prefix="Machine Learning:")

    # --- Slide 3: System Architecture & ETL ---
    _, tf = add_standard_slide("System Architecture & ETL Pipeline")
    add_bullet(tf, "Generate 100K+ transactional records (orders, payments, products, customers) using Pareto distributions and seasonal multipliers.", bold_prefix="Data Extraction:")
    add_bullet(tf, "Validate types, drop duplicate orders, handle missing values, and handle outlier quantities.", bold_prefix="Data Cleaning:")
    add_bullet(tf, "Compute dynamic derived fields: Revenue, Profit Margin %, Month, Quarter, and Year.", bold_prefix="Feature Engineering:")
    add_bullet(tf, "Define foreign keys, primary keys, and schema indexes (e.g. on order_date, customer_id, product_id) using SQLAlchemy.", bold_prefix="Target Database:")
    add_bullet(tf, "Automatic fallback to SQLite if PostgreSQL connection parameters are not specified.", bold_prefix="Database Portability:")

    # --- Slide 4: Advanced SQL Queries ---
    _, tf = add_standard_slide("Advanced SQL Analytical Pipelines")
    add_bullet(tf, "Write 30+ categorized SQL scripts demonstrating multi-level data extraction.", bold_prefix="SQL Query Suite:")
    add_bullet(tf, "Group bys, aggregations, inner joins, outer joins, and basic filtering constraints.", bold_prefix="Basic Queries (1-10):")
    add_bullet(tf, "Common Table Expressions (CTEs), nested subqueries, CASE WHEN profitability binning.", bold_prefix="Intermediate Queries (11-20):")
    add_bullet(tf, "Window functions (SUM OVER partition for running totals, AVG OVER partition for moving averages).", bold_prefix="Advanced Queries (21-30+):")
    add_bullet(tf, "Cohort Analysis (retention over 12 months), Year-over-Year (YoY) quarterly growth, and Pareto customer contribution.", bold_prefix="Time & Cohorts:")

    # --- Slide 5: Exploratory Data Analysis ---
    _, tf = add_standard_slide("Exploratory Data Analysis (EDA)")
    add_bullet(tf, "Sales show consistent quarterly growth with massive spikes in November and December (seasonal holiday demand).", bold_prefix="Revenue Trends:")
    add_bullet(tf, "Technology drives 45% of revenue and maintains high profit margins (28%). Office Supplies show low ticket prices but extremely high margins (45%).", bold_prefix="Category Performance:")
    add_bullet(tf, "California, New York, and Texas drive over 50% of revenue. Texas shows profit leakage due to high average discounts (18.5%).", bold_prefix="Geographic Insights:")
    add_bullet(tf, "Furniture (specifically Tables and Bookcases) represents a structural drag on margins, performing as net-negative loss leaders.", bold_prefix="Loss Leaders:")

    # --- Slide 6: RFM Customer Segmentation ---
    _, tf = add_standard_slide("Customer Segmentation (RFM Personas)")
    add_bullet(tf, "Calculated Recency (days since last purchase), Frequency (order count), and Monetary Value (total spend) per customer.", bold_prefix="RFM Engine:")
    add_bullet(tf, "Champions (12% base) - highly active, recent, and high spend. VIP services, referral programs, and early tech access.", bold_prefix="SegmentPersonas:")
    add_bullet(tf, "Loyal Customers (22% base) - buy regularly. Target with personalized cross-sell offers and subscription programs.", bold_prefix="SegmentPersonas:")
    add_bullet(tf, "Potential Loyalists (28% base) - recent single buyers. Target with 90-day engagement emails and second-purchase coupons.", bold_prefix="SegmentPersonas:")
    add_bullet(tf, "At Risk (18% base) - past big spenders inactive in >180 days. Re-engage with high-value coupons and win-back surveys.", bold_prefix="SegmentPersonas:")

    # --- Slide 7: Sales Forecasting Models ---
    _, tf = add_standard_slide("Weekly Sales Forecasting Models")
    add_bullet(tf, "Weekly historical sales aggregated. Engineered lags (1, 2, 4, 8 weeks), rolling averages (4, 8 weeks), and calendar features.", bold_prefix="Feature Prep:")
    add_bullet(tf, "Chronological train-test split (first 3.5 years for training, final 6 months for validation) to avoid data leakage.", bold_prefix="Validation Split:")
    add_bullet(tf, "1. Linear Regression (Baseline), 2. Random Forest Regressor, 3. XGBoost Regressor.", bold_prefix="Models Trained:")
    add_bullet(tf, "Compared Root Mean Squared Error (RMSE), Mean Absolute Error (MAE), and R-squared (R²) Score.", bold_prefix="Model Metrics:")
    add_bullet(tf, "Recursive forecasting using the best-performing model (highest R²) to project revenues 6 months out.", bold_prefix="Future Projections:")

    # --- Slide 8: Executive KPI Dashboard (Power BI) ---
    _, tf = add_standard_slide("Executive KPI Dashboard Design")
    add_bullet(tf, "Star schema relational model linking orders to dimension tables (customers, products, calendar).", bold_prefix="Data Model:")
    add_bullet(tf, "Implemented DAX measures for YTD Sales, AOV, YoY Growth %, Repeat Purchase Rate %, and Customer Retention.", bold_prefix="DAX Calculations:")
    add_bullet(tf, "Executive Summary Tab (high-level KPIs, trends), Geography & Revenue Tab (filled maps, leakage scatters).", bold_prefix="Visual Pages:")
    add_bullet(tf, "Customer RFM Tab (personas distribution), Product Forecast Tab (6-month sales forecast visual, product drill-down).", bold_prefix="Visual Pages:")
    add_bullet(tf, "Modern dark mode palette (#111827 background), glassmorphism card containers, glowing color coding.", bold_prefix="UX Design System:")

    # --- Slide 9: Strategic Recommendations ---
    _, tf = add_standard_slide("Strategic Recommendations & Action Plan")
    add_bullet(tf, "Initiate automated win-back email triggers 30, 60, and 75 days post-purchase to secure the crucial second order before the 90-day cliff.", bold_prefix="1. 90-Day Retention Trigger:")
    add_bullet(tf, "Cap discounts in Texas and Illinois at 15% to stop regional margin leakages, shifting incentives to points/rewards.", bold_prefix="2. Regional Discount Ceilings:")
    add_bullet(tf, "Bundle accessories (webcams, chargers) with high-ticket technology items (phones, copiers) at checkout to boost net profits.", bold_prefix="3. Technology Cross-Selling:")
    add_bullet(tf, "Increase base prices of tables by 8% to cover heavy logistics costs and limit deep clearance discounting.", bold_prefix="4. Furniture Price Optimization:")
    add_bullet(tf, "Refocus acquisition budget on technology and corporate segments which show 2.4x higher CLV than consumer office supply buyers.", bold_prefix="5. High-CLV Acquisition:")

    # Save Presentation
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    prs.save(output_path)
    print(f"Presentation saved successfully at {output_path}!")

if __name__ == "__main__":
    project_root = os.path.dirname(os.path.abspath(__file__))
    presentation_path = os.path.join(project_root, "presentation.pptx")
    create_presentation(presentation_path)
