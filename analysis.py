import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import f_oneway, tukey_hsd

df = pd.read_csv("results/results.csv") # loads results from results.csv (produced from exp-runner.py)

# descriptive statistics
print("\ndescriptive statistics") # common summary stats for each condition (mean, std, min, max, etc.)
print(df.groupby("condition")[["avg_speed", "avg_sense", "population"]].describe())

# trait evolution across generations
fig, axes = plt.subplots(1, 3, figsize=(16, 5)) # create one row of three plots
metrics = [("avg_speed", "Average Speed"), ("avg_sense", "Average Sense Range"), ("population", "Population")]

    # loop through each plot and its metric
for ax, (metric, label) in zip(axes, metrics):
    for condition in ["high", "medium", "low"]: # plot one line per food condoiition on the same plot
        cond_data = df[df["condition"] == condition].groupby("generation")[metric] # group datra by generation for current food condition
        mean = cond_data.mean() # mean value of all reps for all generations
        sem = cond_data.std() / (cond_data.count() ** 0.5) # standard error of the mean, shaded confidence band
        line, = ax.plot(mean.index, mean.values, label=condition) 
        ax.fill_between(mean.index, mean - sem, mean + sem, alpha=0.2, color=line.get_color()) # shaded confidence band shows more variability across reps
    ax.set_title(label)
    ax.set_xlabel("Generation")
    ax.set_ylabel(label)
    ax.legend()



    # One-way ANOVA on final generation traits
final_gen = df[df["generation"] == df["generation"].max()] # filter dataframe to only include final generation to compare end of runs
high = final_gen[final_gen["condition"] == "high"]
medium = final_gen[final_gen["condition"] == "medium"]
low = final_gen[final_gen["condition"] == "low"]

    #  ANOVA tests if avg speed differs across three conditions
print("\none way ANOVA - avg_speed across conditions")
stat, p = f_oneway(high["avg_speed"], medium["avg_speed"], low["avg_speed"])
print(f"F={stat:.4f}, p={p:.4e}")

    # tukey HSD catches which specific pairs of conditions are different from each other
print("\ntukey HSD - avg_speed pairwise comparisons")
result = tukey_hsd(high["avg_speed"], medium["avg_speed"], low["avg_speed"])
print(f"high vs medium: statistic={result.statistic[0][1]:.4f}, p={result.pvalue[0][1]:.4e}")
print(f"high vs low: statistic={result.statistic[0][2]:.4f}, p={result.pvalue[0][2]:.4e}")
print(f"medium vs low: statistic={result.statistic[1][2]:.4f}, p={result.pvalue[1][2]:.4e}")

    # same anova but for avg sense range
print("\none-way ANOVA - avg_sense across conditions")
stat, p = f_oneway(high["avg_sense"], medium["avg_sense"], low["avg_sense"])
print(f"F={stat:.4f}, p={p:.4e}")

    # same tukey procedure but for avg sense range
print("\ntukey HSD - avg_sense pairwise comparisons")
result = tukey_hsd(high["avg_sense"], medium["avg_sense"], low["avg_sense"])
print(f"high vs medium: statistic={result.statistic[0][1]:.4f}, p={result.pvalue[0][1]:.4e}")
print(f"high vs low: statistic={result.statistic[0][2]:.4f}, p={result.pvalue[0][2]:.4e}")
print(f"medium vs low: statistic={result.statistic[1][2]:.4f}, p={result.pvalue[1][2]:.4e}")

plt.tight_layout()
plt.savefig("results/results_figure.png", dpi=300, bbox_inches="tight")
plt.show()

