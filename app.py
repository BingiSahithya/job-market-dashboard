import pandas as pd

# Load CSV dataset
df = pd.read_csv("data/jobs.csv")

print("✅ Dataset Loaded Successfully!\n")

print(df.head())

print("\n📊 Columns in Dataset:")
print(df.columns)
print("\n📊 Dataset Shape:")
print(df.shape)

print("\n📊 Dataset Info:")
print(df.info())

print("\n📊 Missing Values:")
print(df.isnull().sum())

import matplotlib.pyplot as plt

# Top 10 job titles
top_jobs = df['job_title'].value_counts().head(10)

print("\n🔥 Top 10 Job Roles:")
print(top_jobs)

# Plot
plt.figure(figsize=(10,5))
top_jobs.plot(kind='bar')

plt.title("Top 10 Most Demanded Job Roles")
plt.xlabel("Job Title")
plt.ylabel("Number of Jobs")

plt.xticks(rotation=45)
plt.tight_layout()

plt.show()

import matplotlib.pyplot as plt

# Average salary by experience level
avg_salary = df.groupby("experience_level")["salary_in_usd"].mean()

print("\n📊 Average Salary by Experience Level:")
print(avg_salary)

# Plot
avg_salary.plot(kind="bar")

plt.title("Average Salary by Experience Level")
plt.xlabel("Experience Level")
plt.ylabel("Average Salary (USD)")
plt.xticks(rotation=0)

plt.show()

# Top 10 highest paying job titles
top_jobs = df.groupby("job_title")["salary_in_usd"].mean().sort_values(ascending=False).head(10)

print("\n💰 Top 10 Highest Paying Jobs:")
print(top_jobs)

# Plot
plt.figure(figsize=(10,5))
top_jobs.plot(kind="bar")

plt.title("Top 10 Highest Paying Job Roles")
plt.xlabel("Job Title")
plt.ylabel("Average Salary (USD)")
plt.xticks(rotation=45)

plt.show()

# Average salary by company location (country)
country_salary = df.groupby("company_location")["salary_in_usd"].mean().sort_values(ascending=False).head(10)

print("\n🌍 Top Paying Countries:")
print(country_salary)

# Plot
plt.figure(figsize=(10,5))
country_salary.plot(kind="bar")

plt.title("Top 10 Paying Countries (Average Salary)")
plt.xlabel("Country")
plt.ylabel("Average Salary (USD)")
plt.xticks(rotation=45)

plt.show()