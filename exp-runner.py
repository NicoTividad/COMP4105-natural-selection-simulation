import pandas as pd
import coursework
from datetime import datetime


conditions = {"high": 80, "medium": 40, "low": 15} # each food condition with number of food items
repetitions = 10 # number of reps per food condition
all_results = [] # list every result from all food coniditons from all reps

    # loop through each condiiton
for condition_name, food_count in conditions.items():
    for rep in range(repetitions): # for each food condition for 10 reps
        print(f"\nfood condition: {condition_name}")
        print(f"rep: {rep + 1}/{repetitions}")
        log = coursework.runOnce(food_count, seed=rep) # run single simulation with current food condition and rep, seed is for reproducibility
        for entry in log: # label condition and rep number to each entry
            entry["condition"] = condition_name
            entry["rep"] = rep
        all_results.extend(log)

    # convert all_results into a dataframe
df = pd.DataFrame(all_results)
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S") # timestamp for current time and date of when results were produced
df.to_csv(f"results/backups/results_{timestamp}.csv", index=False) 
df.to_csv("results/results.csv", index=False) # results.csv will always be the latest results (used fin analysis.py)
print(f"results saved to results.csv & results_{timestamp}.csv") 
