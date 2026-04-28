import pandas as pd
from sklearn.ensemble import RandomForestRegressor
import pickle

df = pd.read_csv("car data.csv")
df.columns = df.columns.str.strip()

df.drop(['car_name'], axis=1, inplace=True)

df = pd.get_dummies(df, drop_first=True)

X = df.drop('selling_price', axis=1)
y = df['selling_price']

model = RandomForestRegressor()
model.fit(X, y)

pickle.dump(model, open('model.pkl', 'wb'))
pickle.dump(X.columns, open('columns.pkl', 'wb'))

print("✅ Model trained successfully!")