import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import warnings
warnings.filterwarnings('ignore')

class DemandForecaster:
    """
    Forecaster for predicting daily demand.
    """
    def __init__(self):
        self.models = {} # dict of (sku_id, plant_id) -> model dict
        self.historical_data = None
        
    def fit(self, demand_df):
        """
        Trains models on historical daily demand data.
        Features: 7, 14, 28 day lags, rolling means, day-of-week, month.
        Time-based split: last 90 days as test.
        """
        self.historical_data = demand_df.copy()
        self.historical_data['date'] = pd.to_datetime(self.historical_data['date'])
        self.historical_data = self.historical_data.sort_values(by=['sku_id', 'plant_id', 'date'])
        
        grouped = self.historical_data.groupby(['sku_id', 'plant_id'])
        
        for (sku, plant), group in grouped:
            df = group.copy().set_index('date').asfreq('D').fillna(0)
            df['demand_quantity'] = df['demand_quantity'].fillna(0)
            
            for lag in [7, 14, 28]:
                df[f'lag_{lag}'] = df['demand_quantity'].shift(lag)
            df['rolling_mean_7'] = df['demand_quantity'].shift(1).rolling(7).mean()
            df['rolling_mean_14'] = df['demand_quantity'].shift(1).rolling(14).mean()
            df['dayofweek'] = df.index.dayofweek
            df['month'] = df.index.month
            
            df = df.dropna()
            
            if len(df) < 100:
                model_type = 'hw'
                try:
                    hw_model = ExponentialSmoothing(df['demand_quantity'], trend='add', seasonal='add', seasonal_periods=7).fit()
                except:
                    hw_model = ExponentialSmoothing(df['demand_quantity']).fit()
                self.models[(sku, plant)] = {'type': model_type, 'model': hw_model, 'data': df['demand_quantity']}
            else:
                model_type = 'lgb_style'
                
                train = df.iloc[:-90]
                test = df.iloc[-90:]
                
                features = [c for c in df.columns if c != 'demand_quantity' and c not in ['sku_id', 'plant_id']]
                
                X_train, y_train = train[features], train['demand_quantity']
                X_test, y_test = test[features], test['demand_quantity']
                
                gb = GradientBoostingRegressor(n_estimators=50, random_state=42)
                gb.fit(X_train, y_train)
                
                preds = gb.predict(X_test)
                mae = mean_absolute_error(y_test, preds)
                rmse = np.sqrt(mean_squared_error(y_test, preds))
                mape = np.mean(np.abs((y_test - preds) / (y_test + 1e-5))) * 100
                
                self.models[(sku, plant)] = {
                    'type': model_type, 
                    'model': gb, 
                    'metrics': {'MAE': mae, 'RMSE': rmse, 'MAPE': mape},
                    'features': features,
                    'last_date': df.index[-1],
                    'last_data': df
                }
                
    def predict(self, sku_id, plant_id, horizon_days):
        if (sku_id, plant_id) not in self.models:
            return {
                'point_forecast': np.zeros(horizon_days),
                'lower_bound': np.zeros(horizon_days),
                'upper_bound': np.zeros(horizon_days)
            }
            
        model_info = self.models[(sku_id, plant_id)]
        
        if model_info['type'] == 'hw':
            hw = model_info['model']
            preds = hw.forecast(horizon_days).values
            std = np.std(model_info['data'])
            return {
                'point_forecast': preds,
                'lower_bound': np.maximum(0, preds - 1.645 * std),
                'upper_bound': preds + 1.645 * std
            }
        else:
            gb = model_info['model']
            features = model_info['features']
            last_df = model_info['last_data'].copy()
            last_date = model_info['last_date']
            
            preds = []
            current_date = last_date
            
            for _ in range(horizon_days):
                current_date += pd.Timedelta(days=1)
                
                row = {}
                for lag in [7, 14, 28]:
                    row[f'lag_{lag}'] = last_df['demand_quantity'].iloc[-lag]
                row['rolling_mean_7'] = last_df['demand_quantity'].iloc[-7:].mean()
                row['rolling_mean_14'] = last_df['demand_quantity'].iloc[-14:].mean()
                row['dayofweek'] = current_date.dayofweek
                row['month'] = current_date.month
                
                X = pd.DataFrame([row], columns=features)
                pred = gb.predict(X)[0]
                preds.append(pred)
                
                new_row = pd.DataFrame({'demand_quantity': [pred]}, index=[current_date])
                last_df = pd.concat([last_df, new_row])
                
            preds = np.array(preds)
            std = np.std(model_info['last_data']['demand_quantity']) if len(model_info['last_data']) > 0 else 1.0
            
            return {
                'point_forecast': np.maximum(0, preds),
                'lower_bound': np.maximum(0, preds - 1.645 * std),
                'upper_bound': np.maximum(0, preds + 1.645 * std)
            }
