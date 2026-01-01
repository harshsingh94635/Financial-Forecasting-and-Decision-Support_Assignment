import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import numpy as np
from datetime import datetime, timedelta

# Create workbook
wb = openpyxl.Workbook()
wb.remove(wb.active)  # Remove default sheet

# ===== SHEET 1: HISTORICAL DATA =====
ws_data = wb.create_sheet("Historical Data", 0)
ws_data['A1'] = "Financial Historical Data"
ws_data['A1'].font = Font(bold=True, size=14)

# Headers
headers = ["Month", "Date", "Sales Revenue", "Cost of Goods", "Operating Expenses", "Net Profit"]
for col, header in enumerate(headers, 1):
    cell = ws_data.cell(row=3, column=col, value=header)
    cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    cell.font = Font(bold=True, color="FFFFFF")
    cell.alignment = Alignment(horizontal="center")

# Generate sample data (24 months)
start_date = datetime(2024, 1, 1)
np.random.seed(42)

for i in range(24):
    month_num = i + 1
    current_date = start_date + timedelta(days=30*i)
    
    # Sales with trend and seasonality
    base_sales = 100000 + (i * 2000)
    seasonal_factor = 1 + 0.15 * np.sin(2 * np.pi * i / 12)
    noise = np.random.normal(0, 2000)
    sales = base_sales * seasonal_factor + noise
    
    # Costs (70% of sales + fixed costs)
    cogs = sales * 0.70 + np.random.normal(5000, 1000)
    
    # Operating expenses
    op_exp = sales * 0.15 + np.random.normal(3000, 500)
    
    # Net profit
    net_profit = sales - cogs - op_exp
    
    row = 4 + i
    ws_data[f'A{row}'] = month_num
    ws_data[f'B{row}'] = current_date
    ws_data[f'C{row}'] = sales
    ws_data[f'D{row}'] = cogs
    ws_data[f'E{row}'] = op_exp
    ws_data[f'F{row}'] = net_profit
    
    # Format numbers
    for col in range(3, 7):
        ws_data.cell(row=row, column=col).number_format = '$#,##0.00'
    ws_data[f'B{row}'].number_format = 'mm/dd/yyyy'

# Adjust column widths
ws_data.column_dimensions['A'].width = 10
ws_data.column_dimensions['B'].width = 15
ws_data.column_dimensions['C'].width = 16
ws_data.column_dimensions['D'].width = 16
ws_data.column_dimensions['E'].width = 18
ws_data.column_dimensions['F'].width = 14

# ===== SHEET 2: ARIMA FORECAST =====
ws_forecast = wb.create_sheet("ARIMA Forecast", 1)
ws_forecast['A1'] = "ARIMA Forecast Model (Sales Revenue)"
ws_forecast['A1'].font = Font(bold=True, size=14)

# Simple exponential smoothing ARIMA approximation
alpha = 0.3  # Smoothing factor
forecast_months = 12

# Headers
ws_forecast['A3'] = "Period"
ws_forecast['B3'] = "Actual Sales"
ws_forecast['C3'] = "Forecast"
ws_forecast['D3'] = "Error"
ws_forecast['E3'] = "Abs Error"
ws_forecast['F3'] = "Error²"

for col in range(1, 7):
    cell = ws_forecast.cell(row=3, column=col)
    cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
    cell.font = Font(bold=True, color="FFFFFF")
    cell.alignment = Alignment(horizontal="center")

# Extract sales data
sales_data = []
for i in range(24):
    row = 4 + i
    sales_data.append(ws_data[f'C{row}'].value)

# Build forecast model
forecast_values = [sales_data[0]]
errors = []

for i in range(1, 24):
    forecast = forecast_values[-1] + alpha * (sales_data[i-1] - forecast_values[-1])
    forecast_values.append(forecast)

# Future forecast (next 12 months)
last_forecast = forecast_values[-1]
future_forecasts = []
for i in range(forecast_months):
    last_forecast = last_forecast + 2500  # Trend component
    future_forecasts.append(last_forecast)

# Display historical forecast
for i in range(24):
    row = 4 + i
    ws_forecast[f'A{row}'] = i + 1
    ws_forecast[f'B{row}'] = sales_data[i]
    ws_forecast[f'C{row}'] = forecast_values[i]
    ws_forecast[f'D{row}'] = f'=B{row}-C{row}'
    ws_forecast[f'E{row}'] = f'=ABS(D{row})'
    ws_forecast[f'F{row}'] = f'=D{row}^2'
    
    for col in range(2, 7):
        ws_forecast.cell(row=row, column=col).number_format = '$#,##0.00' if col < 4 else '0.00'

# Future forecast section
ws_forecast['A28'] = "Future Forecast"
ws_forecast['A28'].font = Font(bold=True, size=12)

ws_forecast['A29'] = "Period"
ws_forecast['B29'] = "Forecast Sales"
for col in range(1, 3):
    ws_forecast.cell(row=29, column=col).fill = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")
    ws_forecast.cell(row=29, column=col).font = Font(bold=True)

for i, forecast_val in enumerate(future_forecasts):
    row = 30 + i
    ws_forecast[f'A{row}'] = 24 + i + 1
    ws_forecast[f'B{row}'] = forecast_val
    ws_forecast[f'B{row}'].number_format = '$#,##0.00'

# Accuracy metrics section
ws_forecast['A43'] = "Forecast Accuracy Metrics"
ws_forecast['A43'].font = Font(bold=True, size=12)

ws_forecast['A45'] = "MAPE (Mean Absolute Percentage Error):"
ws_forecast['B45'] = "=AVERAGE(E4:E27)/AVERAGE(B4:B27)"
ws_forecast['B45'].number_format = '0.00%'

ws_forecast['A46'] = "RMSE (Root Mean Square Error):"
ws_forecast['B46'] = "=SQRT(AVERAGE(F4:F27))"
ws_forecast['B46'].number_format = '$#,##0.00'

ws_forecast['A47'] = "MAE (Mean Absolute Error):"
ws_forecast['B47'] = "=AVERAGE(E4:E27)"
ws_forecast['B47'].number_format = '$#,##0.00'

# Adjust column widths
ws_forecast.column_dimensions['A'].width = 15
ws_forecast.column_dimensions['B'].width = 16
ws_forecast.column_dimensions['C'].width = 14
ws_forecast.column_dimensions['D'].width = 12
ws_forecast.column_dimensions['E'].width = 12
ws_forecast.column_dimensions['F'].width = 16

# ===== SHEET 3: SCENARIO ANALYSIS =====
ws_scenario = wb.create_sheet("Scenario Analysis", 2)
ws_scenario['A1'] = "Scenario Analysis - Data Table"
ws_scenario['A1'].font = Font(bold=True, size=14)

ws_scenario['A3'] = "Base Case Assumptions:"
ws_scenario['A4'] = "Sales Growth Rate:"
ws_scenario['B4'] = 0.08
ws_scenario['B4'].number_format = '0.00%'

ws_scenario['A5'] = "COGS as % of Sales:"
ws_scenario['B5'] = 0.70
ws_scenario['B5'].number_format = '0%'

ws_scenario['A6'] = "Operating Expense Ratio:"
ws_scenario['B6'] = 0.15
ws_scenario['B6'].number_format = '0%'

# Scenario comparison table
ws_scenario['A9'] = "Scenario Comparison"
ws_scenario['A9'].font = Font(bold=True, size=12)

scenario_headers = ["Scenario", "Sales Growth", "Year 1 Sales", "Year 1 COGS", "Year 1 OpEx", "Year 1 Net Profit", "Profit Margin %"]
for col, header in enumerate(scenario_headers, 1):
    cell = ws_scenario.cell(row=11, column=col, value=header)
    cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    cell.font = Font(bold=True, color="FFFFFF")
    cell.alignment = Alignment(horizontal="center", wrap_text=True)

# Scenarios
scenarios = [
    ("Conservative", "5%", 0.05),
    ("Base Case", "8%", 0.08),
    ("Optimistic", "12%", 0.12),
    ("Aggressive", "15%", 0.15)
]

year1_base_sales = 1200000  # Annual base from monthly data
for idx, (scenario_name, growth_label, growth_rate) in enumerate(scenarios):
    row = 12 + idx
    
    year1_sales = year1_base_sales * (1 + growth_rate)
    year1_cogs = year1_sales * 0.70
    year1_opex = year1_sales * 0.15
    year1_profit = year1_sales - year1_cogs - year1_opex
    profit_margin = year1_profit / year1_sales
    
    ws_scenario[f'A{row}'] = scenario_name
    ws_scenario[f'B{row}'] = growth_rate
    ws_scenario[f'C{row}'] = year1_sales
    ws_scenario[f'D{row}'] = year1_cogs
    ws_scenario[f'E{row}'] = year1_opex
    ws_scenario[f'F{row}'] = year1_profit
    ws_scenario[f'G{row}'] = profit_margin
    
    ws_scenario[f'B{row}'].number_format = '0.00%'
    for col in range(3, 7):
        ws_scenario.cell(row=row, column=col).number_format = '$#,##0'
    ws_scenario[f'G{row}'].number_format = '0.00%'

# Data Table for sensitivity analysis
ws_scenario['A18'] = "Sensitivity Analysis - Sales Impact"
ws_scenario['A18'].font = Font(bold=True, size=12)

ws_scenario['A20'] = "Profit under different conditions:"
ws_scenario['A21'] = "Sales Growth Rate →"

growth_rates = [0.03, 0.05, 0.08, 0.10, 0.12, 0.15]
for idx, rate in enumerate(growth_rates):
    ws_scenario.cell(row=21, column=2+idx, value=rate)
    ws_scenario.cell(row=21, column=2+idx).number_format = '0%'

cogs_ratios = [0.65, 0.70, 0.75]
for idx, ratio in enumerate(cogs_ratios):
    ws_scenario.cell(row=22+idx, column=1, value=f"COGS {ratio:.0%}")

# Fill in profit values for each combination
for i, growth in enumerate(growth_rates):
    for j, cogs_ratio in enumerate(cogs_ratios):
        sales = year1_base_sales * (1 + growth)
        cogs = sales * cogs_ratio
        opex = sales * 0.15
        profit = sales - cogs - opex
        
        ws_scenario.cell(row=22+j, column=2+i, value=profit)
        ws_scenario.cell(row=22+j, column=2+i).number_format = '$#,##0'

# Adjust column widths
for col in range(1, 8):
    ws_scenario.column_dimensions[get_column_letter(col)].width = 14

# ===== SHEET 4: GOAL SEEK ANALYSIS =====
ws_goal = wb.create_sheet("Goal Seek Analysis", 3)
ws_goal['A1'] = "Goal Seek - Budget Planning"
ws_goal['A1'].font = Font(bold=True, size=14)

ws_goal['A3'] = "Target Net Profit Goal:"
ws_goal['B3'] = 500000
ws_goal['B3'].number_format = '$#,##0'

ws_goal['A5'] = "What Sales Revenue is Needed to Achieve Target Profit?"
ws_goal['A6'] = "Target Profit:"
ws_goal['B6'] = 500000
ws_goal['B6'].number_format = '$#,##0'

ws_goal['A7'] = "COGS Ratio:"
ws_goal['B7'] = 0.70
ws_goal['B7'].number_format = '0%'

ws_goal['A8'] = "OpEx Ratio:"
ws_goal['B8'] = 0.15
ws_goal['B8'].number_format = '0%'

ws_goal['A10'] = "Required Sales Revenue:"
ws_goal['B10'] = "=(B6)/(1-B7-B8)"
ws_goal['B10'].number_format = '$#,##0'

ws_goal['A11'] = "Profit Margin %:"
ws_goal['B11'] = "=1-B7-B8"
ws_goal['B11'].number_format = '0.00%'

# Multiple goal scenarios
ws_goal['A14'] = "Multiple Profit Goals"
ws_goal['A14'].font = Font(bold=True, size=12)

goal_headers = ["Profit Goal", "COGS Ratio", "OpEx Ratio", "Required Sales", "Sales Increase Needed"]
for col, header in enumerate(goal_headers, 1):
    cell = ws_goal.cell(row=16, column=col, value=header)
    cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
    cell.font = Font(bold=True, color="FFFFFF")

profit_goals = [400000, 500000, 600000, 700000]
current_avg_sales = year1_base_sales

for idx, goal in enumerate(profit_goals):
    row = 17 + idx
    required_sales = goal / (1 - 0.70 - 0.15)
    increase_needed = required_sales - current_avg_sales
    
    ws_goal[f'A{row}'] = goal
    ws_goal[f'B{row}'] = 0.70
    ws_goal[f'C{row}'] = 0.15
    ws_goal[f'D{row}'] = required_sales
    ws_goal[f'E{row}'] = increase_needed
    
    ws_goal[f'A{row}'].number_format = '$#,##0'
    ws_goal[f'B{row}'].number_format = '0%'
    ws_goal[f'C{row}'].number_format = '0%'
    ws_goal[f'D{row}'].number_format = '$#,##0'
    ws_goal[f'E{row}'].number_format = '$#,##0'

# Budget constraint analysis
ws_goal['A23'] = "Budget Constraint Analysis"
ws_goal['A23'].font = Font(bold=True, size=12)

ws_goal['A25'] = "Available Budget for OpEx:"
ws_goal['B25'] = 250000
ws_goal['B25'].number_format = '$#,##0'

ws_goal['A26'] = "Required Sales for Budget:"
ws_goal['B26'] = "=B25/(B8)"
ws_goal['B26'].number_format = '$#,##0'

ws_goal['A27'] = "Gap Analysis (Shortfall/Surplus):"
ws_goal['B27'] = "=B26-AVERAGE(B4:B27)*12"
ws_goal['B27'].number_format = '$#,##0'

ws_goal.column_dimensions['A'].width = 25
ws_goal.column_dimensions['B'].width = 16
ws_goal.column_dimensions['C'].width = 14
ws_goal.column_dimensions['D'].width = 16
ws_goal.column_dimensions['E'].width = 18

# ===== SHEET 5: DASHBOARD =====
ws_dash = wb.create_sheet("Dashboard", 4)
ws_dash['A1'] = "Financial Forecasting Dashboard"
ws_dash['A1'].font = Font(bold=True, size=16, color="FFFFFF")
ws_dash['A1'].fill = PatternFill(start_color="203864", end_color="203864", fill_type="solid")
ws_dash.merge_cells('A1:D1')

# Summary metrics
ws_dash['A3'] = "Key Metrics Summary"
ws_dash['A3'].font = Font(bold=True, size=12)

metrics = [
    ("Average Historical Sales", "=AVERAGE('Historical Data'!C4:C27)", "$#,##0.00"),
    ("Total Net Profit (24m)", "=SUM('Historical Data'!F4:F27)", "$#,##0.00"),
    ("Forecast MAPE", "='ARIMA Forecast'!B45", "0.00%"),
    ("Forecast RMSE", "='ARIMA Forecast'!B46", "$#,##0.00"),
    ("Year 1 Base Forecast", "=SUM('ARIMA Forecast'!B30:B41)", "$#,##0.00"),
    ("Required Sales (Goal Seek)", "='Goal Seek Analysis'!B10", "$#,##0.00"),
]

for idx, (label, formula, fmt) in enumerate(metrics):
    row = 5 + idx
    ws_dash[f'A{row}'] = label
    ws_dash[f'B{row}'] = formula
    ws_dash[f'B{row}'].number_format = fmt
    ws_dash[f'B{row}'].font = Font(bold=True, size=11)
    ws_dash[f'B{row}'].fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")

ws_dash.column_dimensions['A'].width = 30
ws_dash.column_dimensions['B'].width = 18

# ===== ADD CHARTS TO DASHBOARD =====
from openpyxl.chart import LineChart, BarChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.marker import DataPoint
from openpyxl.drawing.line import LineProperties
from openpyxl.drawing.fill import SolidColorFillProperties, ColorChoice

# Chart 1: Sales Forecast Line Chart
chart1 = LineChart()
chart1.title = "Sales Forecast - 12 Months Ahead"
chart1.title.text.rich.paragraphs[0].pPr.defRPr.sz = 1400  # Font size
chart1.style = 12
chart1.y_axis.title = 'Sales ($)'
chart1.y_axis.title.text.rich.paragraphs[0].pPr.defRPr.sz = 1000
chart1.x_axis.title = 'Month'
chart1.x_axis.title.text.rich.paragraphs[0].pPr.defRPr.sz = 1000
chart1.height = 10
chart1.width = 15
chart1.legend.position = 'r'

# Add data to chart from ARIMA Forecast sheet
data1 = Reference(ws_forecast, min_col=2, min_row=30, max_row=41)
cats1 = Reference(ws_forecast, min_col=1, min_row=30, max_row=41)
chart1.add_data(data1, titles_from_data=True)
chart1.set_categories(cats1)
chart1.series[0].graphicalProperties.line.solidFill = "0070C0"
chart1.series[0].graphicalProperties.line.width = 25000
chart1.series[0].marker.symbol = "circle"
chart1.series[0].marker.size = 7
chart1.series[0].dLbls = DataLabelList()
chart1.series[0].dLbls.showVal = True

ws_dash.add_chart(chart1, "D3")

# Chart 2: Scenario Comparison Bar Chart - Multiple colors
chart2 = BarChart()
chart2.type = "col"
chart2.title = "Scenario Analysis - Profit Comparison"
chart2.title.text.rich.paragraphs[0].pPr.defRPr.sz = 1400
chart2.style = 10
chart2.y_axis.title = 'Net Profit ($)'
chart2.y_axis.title.text.rich.paragraphs[0].pPr.defRPr.sz = 1000
chart2.x_axis.title = 'Scenarios'
chart2.x_axis.title.text.rich.paragraphs[0].pPr.defRPr.sz = 1000
chart2.height = 10
chart2.width = 15
chart2.legend.position = 'r'
chart2.grouping = "percentStacked"

# Add scenario data
data2 = Reference(ws_scenario, min_col=6, min_row=11, max_row=15)
cats2 = Reference(ws_scenario, min_col=1, min_row=11, max_row=15)
chart2.add_data(data2, titles_from_data=True)
chart2.set_categories(cats2)
chart2.series[0].graphicalProperties.solidFill = "70AD47"
chart2.series[0].dLbls = DataLabelList()
chart2.series[0].dLbls.showVal = True

# Add different colors for each bar
colors_scenario = ["70AD47", "00B050", "92D050", "C6E0B4"]
for idx, color in enumerate(colors_scenario):
    pt = DataPoint(idx=idx)
    pt.graphicalProperties.solidFill = color
    chart2.series[0].data_points.append(pt)

ws_dash.add_chart(chart2, "D20")

# Chart 3: Historical Sales vs Forecast Comparison - Different colors
chart3 = LineChart()
chart3.title = "Historical Sales vs Forecast Accuracy"
chart3.title.text.rich.paragraphs[0].pPr.defRPr.sz = 1400
chart3.style = 13
chart3.y_axis.title = 'Sales ($)'
chart3.y_axis.title.text.rich.paragraphs[0].pPr.defRPr.sz = 1000
chart3.x_axis.title = 'Period'
chart3.x_axis.title.text.rich.paragraphs[0].pPr.defRPr.sz = 1000
chart3.height = 10
chart3.width = 15
chart3.legend.position = 'r'

# Historical actual
actual_data = Reference(ws_forecast, min_col=2, min_row=3, max_row=27)
forecast_data = Reference(ws_forecast, min_col=3, min_row=3, max_row=27)
cats3 = Reference(ws_forecast, min_col=1, min_row=3, max_row=27)

chart3.add_data(actual_data, titles_from_data=True)
chart3.add_data(forecast_data, titles_from_data=True)
chart3.set_categories(cats3)

# Red line for actual
chart3.series[0].graphicalProperties.line.solidFill = "E74C3C"
chart3.series[0].graphicalProperties.line.width = 25000
chart3.series[0].marker.symbol = "square"
chart3.series[0].marker.size = 6

# Blue line for forecast
chart3.series[1].graphicalProperties.line.solidFill = "3498DB"
chart3.series[1].graphicalProperties.line.width = 25000
chart3.series[1].marker.symbol = "diamond"
chart3.series[1].marker.size = 6

ws_dash.add_chart(chart3, "D37")

# Chart 4: Cost Distribution Bar Chart - Multiple distinct colors
chart4 = BarChart()
chart4.type = "col"
chart4.title = "Profit Distribution by Cost Component"
chart4.title.text.rich.paragraphs[0].pPr.defRPr.sz = 1400
chart4.style = 11
chart4.y_axis.title = 'Percentage (%)'
chart4.y_axis.title.text.rich.paragraphs[0].pPr.defRPr.sz = 1000
chart4.height = 10
chart4.width = 15
chart4.legend.position = 'r'

# Create breakdown data in hidden area
ws_dash['D50'] = 'Cost Category'
ws_dash['E50'] = 'Percentage'
ws_dash['D51'] = 'COGS (70%)'
ws_dash['E51'] = 70
ws_dash['D52'] = 'OpEx (15%)'
ws_dash['E52'] = 15
ws_dash['D53'] = 'Profit (15%)'
ws_dash['E53'] = 15

breakdown_data = Reference(ws_dash, min_col=5, min_row=50, max_row=53)
breakdown_cats = Reference(ws_dash, min_col=4, min_row=50, max_row=53)
chart4.add_data(breakdown_data, titles_from_data=True)
chart4.set_categories(breakdown_cats)
chart4.series[0].dLbls = DataLabelList()
chart4.series[0].dLbls.showVal = True

# Different colors for each cost component
cost_colors = ["C55A11", "FFC000", "70AD47"]  # COGS (orange), OpEx (yellow), Profit (green)
for idx, color in enumerate(cost_colors):
    pt = DataPoint(idx=idx)
    pt.graphicalProperties.solidFill = color
    chart4.series[0].data_points.append(pt)

ws_dash.add_chart(chart4, "L3")

# Save workbook
wb.save('Financial_Forecasting_Model.xlsx')
print("✓ Excel workbook created: Financial_Forecasting_Model.xlsx")
print("✓ Dashboard now includes 4 professional visualization charts!")
