import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import joblib

class CongestionPredictor:
    def __init__(self):
        self.model = None
        self.label_encoders = {}
        self.features = ['hour', 'is_peak_hour', 'is_weekend', 'vehicle_type_encoded', 
                        'payment_method_encoded', 'lane_encoded']
        
    def prepare_data(self, df):
        """Prepare data for training"""
        # Encode categorical variables
        categorical_columns = ['vehicle_type', 'payment_method', 'lane']
        
        for col in categorical_columns:
            if col not in self.label_encoders:
                self.label_encoders[col] = LabelEncoder()
            df[f'{col}_encoded'] = self.label_encoders[col].fit_transform(df[col])
        
        # Extract time features
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
        df['is_peak_hour'] = ((df['hour'] >= 7) & (df['hour'] <= 10) | 
                             (df['hour'] >= 17) & (df['hour'] <= 20)).astype(int)
        
        return df
    
    def train(self, df):
        """Train the congestion prediction model"""
        df = self.prepare_data(df)
        
        # Create target variable (congestion score)
        df['congestion_score'] = df.groupby('timestamp')['processing_time'].transform('sum')
        
        X = df[self.features]
        y = df['congestion_score']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.model.fit(X_train, y_train)
        
        # Calculate feature importance
        feature_importance = dict(zip(self.features, self.model.feature_importances_))
        
        return self.model.score(X_test, y_test), feature_importance
    
    def predict_congestion(self, hour, is_peak_hour, is_weekend, vehicle_mix, payment_mix):
        """Predict congestion for given parameters"""
        if self.model is None:
            return "Model not trained", 0
            
        # Create prediction input
        prediction_data = []
        
        for vehicle_type in ['Car', 'Truck', 'Bus', 'Motorcycle', 'Emergency']:
            for payment_method in ['Cash', 'ETC', 'Digital']:
                for lane in ['Lane_1', 'Lane_2', 'Lane_3', 'Lane_4', 'Lane_5']:
                    input_features = [
                        hour,
                        is_peak_hour,
                        is_weekend,
                        self.label_encoders['vehicle_type'].transform([vehicle_type])[0],
                        self.label_encoders['payment_method'].transform([payment_method])[0],
                        self.label_encoders['lane'].transform([lane])[0]
                    ]
                    prediction_data.append(input_features)
        
        predictions = self.model.predict(prediction_data)
        avg_congestion = np.mean(predictions)
        
        if avg_congestion < 100:
            level = "Low"
        elif avg_congestion < 300:
            level = "Medium"
        else:
            level = "High"
            
        return level, avg_congestion

# Pre-trained model simulation
def load_pretrained_model():
    """Simulate loading a pre-trained model"""
    predictor = CongestionPredictor()
    # In real implementation, you would load actual trained model
    return predictor