import pandas as pd
import random
pd.set_option('display.max_colwidth', None)

# Getting the initial data
jeopardy_data = pd.read_csv('jeopardy.csv')

# Cleaning the data columns
jeopardy_data = jeopardy_data.rename(columns = {" Air Date": "Air Date", " Round" : "Round", " Category": "Category", " Value": "Value", " Question":"Question", " Answer": "Answer"})
print(jeopardy_data.columns)

# Filter for questions that contains all the words in the dataset and fixing capitalization issue
def data_filter(data, words):
    filter = lambda x: all(word.lower() in x.lower() for word in words)
    return data.loc[data["Question"].apply(filter)]

# Testing the function
filtered = data_filter(jeopardy_data, ["king", "England"])
print(filtered["Question"])

# Converting the value column to floats - adding a column
jeopardy_data["Float Value"] = jeopardy_data["Value"].apply(lambda x: float(x[1:].replace(',','')) if x != "no value" else 0)

# Filtering the dataset and finding the average value of those questions
filtered = data_filter(jeopardy_data, ["King"])
print(filtered["Float Value"].mean())

# Function that returns the count of unique answers to all the questions in the dataset
def answer_counter(data):
    return data["Answer"].value_counts()

# Testing the answer count function
print(answer_counter(filtered))

# Computer count before and after 2000
# Making a year column
jeopardy_data["Year"] = jeopardy_data["Air Date"].str[:4]
jeopardy_data.Year = pd.to_numeric(jeopardy_data.Year)

# Counting it up by word
def word_counter(data, words):
    filtered = data_filter(data, words)
    questions_nineties = filtered[filtered.Year < 2000]
    questions_nineties = len(questions_nineties[questions_nineties.Year >= 1990])
    questions_thokays = len(filtered[filtered.Year >= 2000])
    return f'Questions 1990s: {questions_nineties}; Questions 2000s: {questions_thokays}'

print(word_counter(jeopardy_data, ["Computer"]))

# Is there a connection between round and category
def category_round(data):
    rounds = data["Round"].unique()
    my_lambda = lambda category: all(category in category for round in rounds)
    filtered = data.loc[data["Round"].apply(my_lambda)]
    result = filtered.groupby(['Round', 'Category'])['Question'].count().reset_index()
    return result

print(category_round(jeopardy_data))

# What (common) category has on average the highest value?

def category_avg_value(data, top_n=1, min_questions=10):
    avg_values = (data.groupby("Category")["Float Value"]
                  .agg(["mean", "count"])
                  .query(f"count >= {min_questions}")
                  ["mean"]
                  .sort_values(ascending=False))

    if top_n == 1:
        return f'Top category: {avg_values.index[0]} (avg. ${avg_values.iloc[0]:.2f})'
    else:
        return avg_values.head(top_n)


print(category_avg_value(jeopardy_data, min_questions=10))

# Quiz yourself!


def quiz(data):
    # Pick a random question
    number = random.randint(0, len(data["Question"]) - 1)
    question = data["Question"].iloc[number]
    correct_answer = data["Answer"].iloc[number]
    cash_value = data["Float Value"].iloc[number]

    # Get 3 random wrong answers (making sure they're not the correct answer)
    wrong_answers = (data[data["Answer"] != correct_answer]["Answer"]
                     .sample(3)
                     .tolist())

    # Combine and shuffle all options
    options = wrong_answers + [correct_answer]
    random.shuffle(options)

    # Display question and options
    print("\n" + question)
    labels = ["A", "B", "C", "D"]
    for label, option in zip(labels, options):
        print(f"  {label}: {option}")

    # Find which label the correct answer ended up at
    correct_label = labels[options.index(correct_answer)]

    # Get user input and validate it
    while True:
        answer = input("Your answer (A/B/C/D): ").strip().upper()
        if answer in labels:
            break
        print("Please enter A, B, C, or D.")

    if answer == correct_label:
        print(f"Correct! You won ${cash_value:.0f}!")
        return cash_value
    else:
        print(f"Wrong! The correct answer was {correct_label}: {correct_answer}")
        return 0

def game(data):
    prize = 0
    for n in range(5):
        prize += quiz(data)
    print("\nThanks for playing!")
    print(f"You won: ${prize:.0f}")

game(jeopardy_data)


