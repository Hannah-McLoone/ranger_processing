from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

df_loaded = pd.read_csv('features_speed_and_rank.csv')




# If you need X and y back:
X_loaded = df_loaded.iloc[:, :-2].values  # All columns except the last
y_loaded = df_loaded.iloc[:, -2].values   # Last column (speed)
intensity = df_loaded.iloc[:, -1].values

# Train/test split
X_train, X_test, y_train, y_test, intensity_train, intensity_test= train_test_split(X_loaded, y_loaded,intensity, test_size=0.2, random_state=42)

scaler = StandardScaler() # MinMaxScaler for bounded or RobustScaler for heavy outliers
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)


model = RandomForestRegressor()
model.fit(X_train_scaled, y_train, sample_weight=intensity_train)

y_pred = model.predict(X_test_scaled)

# Evaluation with sample weights (intensity_test)
r2 = r2_score(y_test, y_pred, sample_weight=intensity_test)
mae = mean_absolute_error(y_test, y_pred, sample_weight=intensity_test)
rmse = np.sqrt(mean_squared_error(y_test, y_pred, sample_weight=intensity_test))