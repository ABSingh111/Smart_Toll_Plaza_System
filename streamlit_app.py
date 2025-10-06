import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import threading

from utils import TollDataGenerator, calculate_congestion_level, optimize_lanes
from model import load_pretrained_model

# Page configuration
st.set_page_config(
    page_title="Smart Toll Plaza Congestion Predictor",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
    }
    .emergency-alert {
        background-color: #ffcccc;
        padding: 1rem;
        border-radius: 10px;
        border: 2px solid #ff0000;
        animation: blink 1s infinite;
    }
    @keyframes blink {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
</style>
""", unsafe_allow_html=True)

class TollPlazaDashboard:
    def __init__(self):
        self.data_generator = TollDataGenerator()
        self.model = load_pretrained_model()
        self.realtime_data = pd.DataFrame()
        self.historical_data = None
        
    def generate_historical_data(self):
        """Generate and cache historical data"""
        if self.historical_data is None:
            with st.spinner("Generating historical data..."):
                self.historical_data = self.data_generator.generate_historical_data(days=7)
        return self.historical_data
    
    def update_realtime_data(self):
        """Update real-time data"""
        self.realtime_data = self.data_generator.generate_realtime_data()
    
    def create_dashboard(self):
        """Main dashboard function"""
        
        # Header
        st.markdown('<h1 class="main-header">🚗 Smart Toll Plaza Congestion Predictor</h1>', 
                   unsafe_allow_html=True)
        
        # Sidebar
        st.sidebar.title("Configuration")
        simulation_speed = st.sidebar.slider("Simulation Speed", 1, 10, 5)
        auto_refresh = st.sidebar.checkbox("Auto-refresh", value=True)
        
        if st.sidebar.button("Generate Emergency Vehicle"):
            self.trigger_emergency_vehicle()
        
        # Generate data
        historical_data = self.generate_historical_data()
        self.update_realtime_data()
        
        # Main dashboard layout
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.subheader("📊 Real-time Metrics")
            self.display_realtime_metrics()
        
        with col2:
            st.subheader("🚨 Congestion Alert")
            self.display_congestion_alerts()
        
        with col3:
            st.subheader("💡 Optimization Suggestions")
            self.display_optimization_suggestions()
        
        # Charts row
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Traffic Flow Analysis")
            self.display_traffic_flow_chart(historical_data)
        
        with col2:
            st.subheader("🕒 Peak Hour Prediction")
            self.display_peak_hour_prediction(historical_data)
        
        # Additional charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🚦 Lane Performance")
            self.display_lane_performance(historical_data)
        
        with col2:
            st.subheader("💰 Revenue Optimization")
            self.display_revenue_analysis(historical_data)
        
        # Auto-refresh
        if auto_refresh:
            time.sleep(5/simulation_speed)
            st.rerun()
    
    def display_realtime_metrics(self):
        """Display real-time metrics"""
        current_time = datetime.now()
        
        total_vehicles = len(self.realtime_data)
        etc_vehicles = len(self.realtime_data[self.realtime_data['payment_method'] == 'ETC'])
        emergency_vehicles = len(self.realtime_data[self.realtime_data['vehicle_type'] == 'Emergency'])
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Total Vehicles", total_vehicles)
            st.metric("ETC Vehicles", etc_vehicles)
        
        with col2:
            st.metric("Emergency Vehicles", emergency_vehicles)
            st.metric("Current Time", current_time.strftime("%H:%M:%S"))
        
        # Vehicle type distribution
        if not self.realtime_data.empty:
            vehicle_dist = self.realtime_data['vehicle_type'].value_counts()
            fig = px.pie(values=vehicle_dist.values, names=vehicle_dist.index, 
                        title="Vehicle Type Distribution")
            st.plotly_chart(fig, use_container_width=True)
    
    def display_congestion_alerts(self):
        """Display congestion alerts and predictions"""
        if not self.realtime_data.empty:
            # Calculate congestion metrics
            lanes = self.realtime_data['lane'].unique()
            congestion_data = []
            
            for lane in lanes:
                lane_data = self.realtime_data[self.realtime_data['lane'] == lane]
                queue_length = len(lane_data)
                avg_processing_time = 20  # Simulated average processing time
                
                congestion_level, color = calculate_congestion_level(queue_length, avg_processing_time)
                congestion_data.append({
                    'Lane': lane,
                    'Queue Length': queue_length,
                    'Congestion Level': congestion_level,
                    'Color': color
                })
            
            congestion_df = pd.DataFrame(congestion_data)
            
            # Display congestion status
            for _, row in congestion_df.iterrows():
                st.markdown(f"""
                <div style="background-color: {row['Color']}20; padding: 10px; border-radius: 5px; 
                          border-left: 5px solid {row['Color']}; margin: 5px 0;">
                    <strong>{row['Lane']}</strong>: {row['Congestion Level']} 
                    (Queue: {row['Queue Length']})
                </div>
                """, unsafe_allow_html=True)
            
            # Emergency vehicle detection
            emergency_vehicles = self.realtime_data[self.realtime_data['vehicle_type'] == 'Emergency']
            if not emergency_vehicles.empty:
                st.markdown('<div class="emergency-alert">🚑 EMERGENCY VEHICLE DETECTED - PRIORITY ROUTING ACTIVE</div>', 
                          unsafe_allow_html=True)
    
    def display_optimization_suggestions(self):
        """Display dynamic lane management suggestions"""
        suggestions = optimize_lanes(self.realtime_data, 
                                   len(self.realtime_data[self.realtime_data['vehicle_type'] == 'Emergency']) > 0)
        
        for suggestion in suggestions:
            st.info(suggestion)
        
        # Revenue optimization tip
        etc_rate = len(self.realtime_data[self.realtime_data['payment_method'] == 'ETC']) / max(1, len(self.realtime_data))
        if etc_rate < 0.3:
            st.warning("💡 Low ETC adoption: Consider promoting digital payments to reduce processing time")
        elif etc_rate > 0.7:
            st.success("✅ High ETC adoption: Excellent for revenue optimization and traffic flow")
    
    def display_traffic_flow_chart(self, historical_data):
        """Display traffic flow analysis chart"""
        hourly_traffic = historical_data.groupby(historical_data['timestamp'].dt.hour).size()
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=hourly_traffic.index, y=hourly_traffic.values,
                               mode='lines+markers', name='Vehicles per Hour',
                               line=dict(color='blue', width=3)))
        
        fig.update_layout(
            title="Hourly Traffic Pattern (Last 7 Days)",
            xaxis_title="Hour of Day",
            yaxis_title="Number of Vehicles",
            template="plotly_white"
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def display_peak_hour_prediction(self, historical_data):
        """Display peak hour prediction"""
        # Simulate peak hour prediction
        hours = list(range(24))
        predicted_congestion = [
            "High" if (7 <= h <= 10) or (17 <= h <= 20) else "Low" 
            for h in hours
        ]
        
        prediction_df = pd.DataFrame({
            'Hour': hours,
            'Predicted Congestion': predicted_congestion
        })
        
        fig = px.bar(prediction_df, x='Hour', y='Predicted Congestion',
                    color='Predicted Congestion',
                    color_discrete_map={'High': 'red', 'Medium': 'orange', 'Low': 'green'},
                    title="Peak Hour Congestion Prediction")
        
        st.plotly_chart(fig, use_container_width=True)
    
    def display_lane_performance(self, historical_data):
        """Display lane performance analysis"""
        lane_performance = historical_data.groupby('lane')['processing_time'].mean().reset_index()
        
        fig = px.bar(lane_performance, x='lane', y='processing_time',
                    title="Average Processing Time per Lane",
                    color='processing_time',
                    color_continuous_scale='RdYlGn_r')
        
        fig.update_layout(xaxis_title="Lane", yaxis_title="Average Processing Time (seconds)")
        st.plotly_chart(fig, use_container_width=True)
    
    def display_revenue_analysis(self, historical_data):
        """Display revenue optimization analysis"""
        revenue_data = historical_data.copy()
        
        # Simulate toll charges
        toll_rates = {'Car': 50, 'Truck': 100, 'Bus': 75, 'Motorcycle': 25, 'Emergency': 0}
        revenue_data['toll_charge'] = revenue_data['vehicle_type'].map(toll_rates)
        
        hourly_revenue = revenue_data.groupby(revenue_data['timestamp'].dt.hour)['toll_charge'].sum()
        
        fig = px.area(hourly_revenue, x=hourly_revenue.index, y=hourly_revenue.values,
                     title="Hourly Revenue Pattern",
                     labels={'x': 'Hour of Day', 'y': 'Revenue (₹)'})
        
        st.plotly_chart(fig, use_container_width=True)
    
    def trigger_emergency_vehicle(self):
        """Simulate emergency vehicle arrival"""
        emergency_data = {
            'timestamp': [datetime.now()],
            'lane': ['Lane_1'],
            'vehicle_type': ['Emergency'],
            'payment_method': ['ETC']
        }
        self.realtime_data = pd.concat([self.realtime_data, pd.DataFrame(emergency_data)])

def main():
    dashboard = TollPlazaDashboard()
    dashboard.create_dashboard()

if __name__ == "__main__":
    main()