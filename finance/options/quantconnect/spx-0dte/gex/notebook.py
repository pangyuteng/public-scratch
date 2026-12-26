# Single cell execution for QuantConnect Gamma Exposure visualization
from QuantConnect.Research import *
from QuantConnect import *
import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Configure matplotlib
plt.rcParams['figure.figsize'] = (16, 10)
plt.rcParams['font.size'] = 12

# Initialize QuantConnect Research
qb = QuantBook()

# Load data from ObjectStore
object_store_key = "gex_test_20260102"  # Update date as needed
json_data = qb.ObjectStore.Read(object_store_key)
gamma_data = json.loads(json_data)

# Extract data
metadata = gamma_data['metadata']
spot_price = metadata['spot_price']
total_gex = metadata['total_gamma_exposure']
timestamp = metadata['timestamp']

# Convert to DataFrame and sort
df = pd.DataFrame(gamma_data['strike_data'])
df = pd.DataFrame(gamma_data['strike_data']).sort_values('strike')

# Create chart
fig, ax = plt.subplots(figsize=(16, 10))

strikes = df['strike'].values
gex_values = df['total_gex'].values / 1e9  # Convert to billions
colors = ['#2E8B57' if gex >= 0 else '#DC143C' for gex in gex_values]

# Bar chart
ax.bar(strikes, gex_values, color=colors, alpha=0.8, width=2.5)

# SPX price line
ax.axvline(x=spot_price, color='#4169E1', linestyle='--', linewidth=2, 
           label=f'SPX: {spot_price:,.2f}')

# Formatting
ax.set_xlabel('Strike Price', fontsize=14, fontweight='bold')
ax.set_ylabel('Gamma Exposure (Billions $)', fontsize=14, fontweight='bold')
ax.set_title(f'SPX 0DTE Gamma Exposure by Strike\n{timestamp[:10]} at 10:30 AM EST', 
            fontsize=16, fontweight='bold', pad=20)

ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:.1f}B'))
ax.set_xlim(strikes.min() - 10, strikes.max() + 10)
ax.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)
ax.set_axisbelow(True)
ax.legend(loc='upper right', fontsize=12)

# Summary text
textstr = f'Total GEX: ${total_gex/1e9:.2f}B\nStrikes: {len(df)}\nRange: {strikes.min():.0f} - {strikes.max():.0f}'
props = dict(boxstyle='round', facecolor='lightgray', alpha=0.8)
ax.text(0.02, 0.98, textstr, transform=ax.transAxes, fontsize=11,
        verticalalignment='top', bbox=props)

plt.tight_layout()
plt.show()