# --- UPDATED: Added new chart types ---
def generate_code_from_json(chart_details: dict, data_path: str, output_path: str) -> str:
    """Generate safe, templated matplotlib/seaborn code"""
    
    chart_type = chart_details.get("chart_type")
    
    if chart_type == "bar":
        return _build_barplot_template(chart_details, data_path, output_path)
    elif chart_type == "line":
        return _build_lineplot_template(chart_details, data_path, output_path)
    elif chart_type == "scatter":
        return _build_scatterplot_template(chart_details, data_path, output_path)
    elif chart_type == "pie":
        return _build_pieplot_template(chart_details, data_path, output_path)
    elif chart_type == "histogram":
        return _build_histogram_template(chart_details, data_path, output_path)
    elif chart_type == "boxplot":
        return _build_boxplot_template(chart_details, data_path, output_path)
    elif chart_type == "heatmap":
        return _build_heatmap_template(chart_details, data_path, output_path)
    else:
        raise ValueError(f"Unsupported chart type: {chart_type}")

def _build_barplot_template(details: dict, data_path: str, output_path: str) -> str:
    """Fixed template for bar charts using Seaborn"""
    x = details['x_axis']
    y = details['y_axis']
    title = details.get('title', 'Bar Chart')
    
    code = f"""
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# df is loaded in exec() scope
plt.figure(figsize=(10, 6))
sns.barplot(data=df, x='{x}', y='{y}')
plt.title('{title}')
plt.xlabel('{x}')
plt.ylabel('{y}')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('{output_path}', dpi=300, bbox_inches='tight')
"""
    return code

def _build_lineplot_template(details: dict, data_path: str, output_path: str) -> str:
    """Fixed template for line charts using Seaborn"""
    x = details['x_axis']
    y = details['y_axis']
    title = details.get('title', 'Line Chart')
    
    code = f"""
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# df is loaded in exec() scope
plt.figure(figsize=(10, 6))
sns.lineplot(data=df, x='{x}', y='{y}', marker='o')
plt.title('{title}')
plt.xlabel('{x}')
plt.ylabel('{y}')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('{output_path}', dpi=300, bbox_inches='tight')
"""
    return code

def _build_scatterplot_template(details: dict, data_path: str, output_path: str) -> str:
    """Fixed template for scatter plots using Seaborn"""
    x = details['x_axis']
    y = details['y_axis']
    title = details.get('title', 'Scatter Plot')
    
    code = f"""
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# df is loaded in exec() scope
plt.figure(figsize=(10, 6))
sns.scatterplot(data=df, x='{x}', y='{y}', alpha=0.6)
plt.title('{title}')
plt.xlabel('{x}')
plt.ylabel('{y}')
plt.tight_layout()
plt.savefig('{output_path}', dpi=300, bbox_inches='tight')
"""
    return code

def _build_pieplot_template(details: dict, data_path: str, output_path: str) -> str:
    """Fixed template for pie charts (using Matplotlib)"""
    x = details['x_axis'] # Categorical
    y = details['y_axis'] # Numerical
    title = details.get('title', 'Pie Chart')
    
    code = f"""
import matplotlib.pyplot as plt
import pandas as pd

# df is loaded in exec() scope
# Aggregate data for pie chart
data = df.groupby('{x}')['{y}'].sum()

plt.figure(figsize=(10, 8))
plt.pie(data.values, labels=data.index, autopct='%1.1f%%', startangle=90)
plt.title('{title}')
plt.axis('equal') # Equal aspect ratio
plt.tight_layout()
plt.savefig('{output_path}', dpi=300, bbox_inches='tight')
"""
    return code

# --- NEW TEMPLATES ---

def _build_histogram_template(details: dict, data_path: str, output_path: str) -> str:
    """Fixed template for histograms using Seaborn"""
    x = details['x_axis'] # Numerical
    title = details.get('title', 'Histogram')
    
    code = f"""
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# df is loaded in exec() scope
plt.figure(figsize=(10, 6))
sns.histplot(data=df, x='{x}', kde=True)
plt.title('{title}')
plt.xlabel('{x}')
plt.ylabel('Frequency')
plt.tight_layout()
plt.savefig('{output_path}', dpi=300, bbox_inches='tight')
"""
    return code

def _build_boxplot_template(details: dict, data_path: str, output_path: str) -> str:
    """Fixed template for box plots using Seaborn"""
    x = details['x_axis'] # Categorical
    y = details['y_axis'] # Numerical
    title = details.get('title', 'Box Plot')
    
    code = f"""
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# df is loaded in exec() scope
plt.figure(figsize=(10, 6))
sns.boxplot(data=df, x='{x}', y='{y}')
plt.title('{title}')
plt.xlabel('{x}')
plt.ylabel('{y}')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('{output_path}', dpi=300, bbox_inches='tight')
"""
    return code

def _build_heatmap_template(details: dict, data_path: str, output_path: str) -> str:
    """Fixed template for heatmaps using Seaborn"""
    title = details.get('title', 'Correlation Heatmap')
    
    code = f"""
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# df is loaded in exec() scope
# Calculate correlation matrix for numerical columns only
corr = df.select_dtypes(include=['float64', 'int64']).corr()

plt.figure(figsize=(12, 8))
sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm')
plt.title('{title}')
plt.tight_layout()
plt.savefig('{output_path}', dpi=300, bbox_inches='tight')
"""
    return code