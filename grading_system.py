import pandas as pd
import sqlite3
from tkinter import Tk
from tkinter.filedialog import askopenfilename
import matplotlib.pyplot as plt

# Hide Tkinter main window
Tk().withdraw()

print(" MARKS GRADING SYSTEM")
print("-----------------------")

# STEP 1: Select CSV File
file_path = askopenfilename(
    title="Select your CSV file",
    filetypes=[("CSV Files", "*.csv")]
)

if not file_path:
    print(" No file selected. Program stopped.")
    exit()

# STEP 2: Read CSV File

try:
    df = pd.read_csv(file_path)
    print("\n File loaded successfully!\n")
except Exception as e:
    print(f" Error loading file: {e}")
    exit()


# STEP 3: Detect Subject Columns

subject_cols = [col for col in df.columns if col not in ["Student_ID", "Name"]]

if not subject_cols:
    print(" No subject columns found!")
    exit()

# STEP 4: Calculate Total & Percentage
df["Total"] = df[subject_cols].sum(axis=1)
df["Percentage"] = df["Total"] / len(subject_cols)


# STEP 5: Grade Function
def assign_grade(p):
    if p >= 90:
        return "A+"
    elif p >= 80:
        return "A"
    elif p >= 70:
        return "B"
    elif p >= 60:
        return "C"
    elif p >= 50:
        return "D"
    else:
        return "F"

df["Grade"] = df["Percentage"].apply(assign_grade)


# STEP 6: Class Statistics
average = df["Percentage"].mean()
highest = df["Percentage"].max()
lowest = df["Percentage"].min()
pass_count = len(df[df["Grade"] != "F"])
fail_count = len(df[df["Grade"] == "F"])
topper = df.loc[df["Percentage"].idxmax(), "Name"]

# STEP 7: Save Results to Database

conn = sqlite3.connect("database.db")
df.to_sql("results", conn, if_exists="replace", index=False)
conn.commit()

print("===== STUDENT REPORT =====")
print(df.to_string(index=False))

print("\n===== CLASS SUMMARY =====")
print(f"Subjects considered: {len(subject_cols)}")
print(f"Class Average: {average:.2f}%")
print(f"Highest Percentage: {highest:.2f}%")
print(f"Lowest Percentage: {lowest:.2f}%")
print(f"Topper: {topper}")
print(f"Pass: {pass_count} | Fail: {fail_count}")

print("\n Results saved in 'database.db'.")


# STEP 8: Visualization

df_plot = pd.read_sql_query("SELECT Name, Percentage FROM results", conn)

plt.figure(figsize=(10, 5))
plt.bar(df_plot['Name'], df_plot['Percentage'])
plt.title("Student Performance Comparison")
plt.xlabel("Student Name")
plt.ylabel("Percentage")
plt.ylim(0, 100)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

conn.close()
