import matplotlib.pyplot as plt

class ChartGenerator:
    def __init__(self, names, salaries):
        self.names = names
        self.salaries = salaries

    def generate_bar_chart(self):
        plt.bar(self.names, self.salaries)
        plt.title("Employee Salaries")
        plt.savefig("salary_chart.png")

# Data for the bar chart
employee_names = ["Alice", "Bob", "Charlie", "David", "Eve"]
salaries = [60000, 75000, 50000, 90000, 65000]

# Create a chart generator and generate the chart
chart_generator = ChartGenerator(employee_names, salaries)
chart_generator.generate_bar_chart()
