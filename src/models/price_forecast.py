import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
import warnings
warnings.filterwarnings('ignore')

class PriceForecaster:
    def __init__(self):
        self.models = {}
        
    def fit(self, price_df):
        df = price_df.copy()
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values(['sku_id', 'supplier_id', 'date'])
        
        grouped = df.groupby(['sku_id', 'supplier_id'])
        
        for (sku, supp), group in grouped:
            series = group.set_index('date')['price'].asfreq('W').ffill().bfill()
            if len(series) < 10:
                self.models[(sku, supp)] = {'type': 'mean', 'mean': series.mean(), 'std': series.std() if len(series)>1 else 0.1}
            else:
                try:
                    model = ARIMA(series, order=(1, 1, 0)).fit()
                    self.models[(sku, supp)] = {'type': 'arima', 'model': model, 'last_val': series.iloc[-1]}
                except:
                    self.models[(sku, supp)] = {'type': 'mean', 'mean': series.mean(), 'std': series.std()}
                    
    def predict(self, sku_id, supplier_id, horizon_days):
        horizon_weeks = max(1, int(horizon_days / 7.0))
        
        if (sku_id, supplier_id) not in self.models:
            point = np.ones(horizon_days) * 100.0
            return {'point_forecast': point, 'lower_bound': point * 0.9, 'upper_bound': point * 1.1}
            
        mod = self.models[(sku_id, supplier_id)]
        if mod['type'] == 'arima':
            forecast = mod['model'].get_forecast(steps=horizon_weeks)
            mean_w = forecast.predicted_mean.values
            ci_w = forecast.conf_int(alpha=0.1)
            
            point = np.interp(np.linspace(0, horizon_weeks, horizon_days), np.arange(horizon_weeks), mean_w)
            lb = np.interp(np.linspace(0, horizon_weeks, horizon_days), np.arange(horizon_weeks), ci_w.iloc[:, 0].values)
            ub = np.interp(np.linspace(0, horizon_weeks, horizon_days), np.arange(horizon_weeks), ci_w.iloc[:, 1].values)
            
            return {'point_forecast': point, 'lower_bound': lb, 'upper_bound': ub}
        else:
            mean = mod['mean']
            std = mod['std']
            point = np.ones(horizon_days) * mean
            return {'point_forecast': point, 'lower_bound': point - 1.645*std, 'upper_bound': point + 1.645*std}
