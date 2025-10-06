import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

class TollDataGenerator:
    def __init__(self):
        self.vehicle_types = ['Car', 'Truck', 'Bus', 'Motorcycle', 'Emergency']
        self.payment_methods = ['Cash', 'ETC', 'Digital']
        self.lanes = ['Lane_1', 'Lane_2', 'Lane_3', 'Lane_4', 'Lane_5']
        
    def generate_historical_data(self, days=30):
        """Generate historical toll plaza data"""
        data = []
        current_time = datetime.now() - timedelta(days=days)
        
        for _ in range(days * 24 * 60):  # Generate minute-wise data
            current_time += timedelta(minutes=1)
            
            # Peak hour patterns
            hour = current_time.hour
            is_peak_hour = (7 <= hour <= 10) or (17 <= hour <= 20)
            is_weekend = current_time.weekday() >= 5
            
            # Base vehicle count with variations
            base_count = 20 if is_peak_hour else 8
            if is_weekend:
                base_count = int(base_count * 1.3)
                
            vehicle_count = max(1, int(np.random.poisson(base_count)))
            
            for _ in range(vehicle_count):
                vehicle_type = random.choice(self.vehicle_types)
                payment_method = random.choice(self.payment_methods)
                lane = random.choice(self.lanes)
                
                # Processing time based on vehicle type and payment
                if vehicle_type == 'Emergency':
                    processing_time = 5
                elif vehicle_type == 'Motorcycle':
                    processing_time = random.uniform(10, 20)
                elif vehicle_type == 'Car':
                    processing_time = random.uniform(15, 30)
                elif vehicle_type == 'Bus':
                    processing_time = random.uniform(25, 45)
                else:  # Truck
                    processing_time = random.uniform(30, 60)
                    
                # Reduce time for ETC
                if payment_method == 'ETC':
                    processing_time *= 0.4
                elif payment_method == 'Digital':
                    processing_time *= 0.7
                
                data.append({
                    'timestamp': current_time,
                    'vehicle_type': vehicle_type,
                    'payment_method': payment_method,
                    'lane': lane,
                    'processing_time': processing_time,
                    'hour': hour,
                    'is_peak_hour': is_peak_hour,
                    'is_weekend': is_weekend
                })
                
        return pd.DataFrame(data)
    
    def generate_realtime_data(self):
        """Generate real-time simulation data"""
        current_time = datetime.now()
        hour = current_time.hour
        is_peak_hour = (7 <= hour <= 10) or (17 <= hour <= 20)
        
        vehicles = []
        for lane in self.lanes:
            base_count = 15 if is_peak_hour else 6
            vehicle_count = max(0, int(np.random.poisson(base_count)))
            
            for _ in range(vehicle_count):
                vehicle_type = random.choice(self.vehicle_types)
                payment_method = random.choice(self.payment_methods)
                
                vehicles.append({
                    'timestamp': current_time,
                    'lane': lane,
                    'vehicle_type': vehicle_type,
                    'payment_method': payment_method
                })
                
        return pd.DataFrame(vehicles)

def calculate_congestion_level(queue_length, avg_processing_time):
    """Calculate congestion level based on queue and processing time"""
    congestion_score = (queue_length * avg_processing_time) / 60
    
    if congestion_score < 2:
        return "Low", "green"
    elif congestion_score < 5:
        return "Medium", "orange"
    else:
        return "High", "red"

def optimize_lanes(current_traffic, emergency_vehicle=False):
    """Suggest optimal lane configuration"""
    suggestions = []
    
    if emergency_vehicle:
        suggestions.append("🚑 Activate Emergency Lane Priority")
        suggestions.append("📍 Clear Lane 1 for emergency vehicles")
        suggestions.append("⚡ Switch all lanes to ETC-only mode temporarily")
    
    # Check for high truck percentage
    truck_percentage = len(current_traffic[current_traffic['vehicle_type'] == 'Truck']) / len(current_traffic)
    if truck_percentage > 0.3:
        suggestions.append("🚛 Designate Lane 5 for heavy vehicles only")
    
    # Check ETC adoption rate
    etc_percentage = len(current_traffic[current_traffic['payment_method'] == 'ETC']) / len(current_traffic)
    if etc_percentage > 0.6:
        suggestions.append("💳 Convert Lane 2 and 3 to ETC-only lanes")
    elif etc_percentage < 0.2:
        suggestions.append("💰 Add more cash lanes temporarily")
    
    if len(suggestions) == 0:
        suggestions.append("✅ Current lane configuration is optimal")
    
    return suggestions