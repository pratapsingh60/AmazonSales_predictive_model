import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class DataProcessor:
    def __init__(self, file_path):
        self.file_path = file_path
        self.df = None
        self.processed_data = None
        
    def load_data(self):
        """Load and perform initial data cleaning"""
        try:
            self.df = pd.read_csv(self.file_path)
            print(f"Data loaded: {len(self.df)} records")
            print(f"Columns found: {self.df.columns.tolist()}")
            
            # Print first few rows to understand data structure
            print("\nFirst 5 rows of data:")
            print(self.df.head())
            print("\nData types:")
            print(self.df.dtypes)
            
            return self.df
        except Exception as e:
            print(f"Error loading data: {e}")
            return None
    
    def clean_data(self):
        """Perform comprehensive data cleaning with flexible column handling"""
        if self.df is None:
            return None
            
        df = self.df.copy()
        
        # Map column names to expected names (case insensitive)
        column_mapping = {}
        for col in df.columns:
            col_lower = col.lower().strip()
            if 'order' in col_lower and ('id' in col_lower or 'number' in col_lower or '_id' in col_lower):
                column_mapping[col] = 'OrderID'
            elif 'date' in col_lower:
                column_mapping[col] = 'Date'
            elif 'customer' in col_lower and ('id' in col_lower or 'number' in col_lower):
                column_mapping[col] = 'Customer_ID'
            elif 'product' in col_lower and 'category' in col_lower:
                column_mapping[col] = 'Product_Category'
            elif 'product' in col_lower and ('name' in col_lower or 'title' in col_lower):
                column_mapping[col] = 'Product_Name'
            elif 'quantity' in col_lower:
                column_mapping[col] = 'Quantity'
            elif 'unit' in col_lower and 'price' in col_lower:
                column_mapping[col] = 'Unit Price'
            elif ('total' in col_lower and 'sales' in col_lower) or col_lower in ('total_sales_inr', 'total_sales'):
                column_mapping[col] = 'Total Sales'
            elif 'payment' in col_lower:
                column_mapping[col] = 'Payment Method'
            elif 'delivery' in col_lower or 'status' in col_lower:
                column_mapping[col] = 'Delivery Status'
            elif 'review' in col_lower and 'rating' in col_lower:
                column_mapping[col] = 'Review Rating'
            elif 'review' in col_lower and ('text' in col_lower or 'comment' in col_lower):
                column_mapping[col] = 'Review Text'
            elif 'state' in col_lower:
                column_mapping[col] = 'State'
            elif 'country' in col_lower:
                column_mapping[col] = 'Country'
        
        # Rename columns
        df = df.rename(columns=column_mapping)
        
        print(f"Column mapping applied: {column_mapping}")
        print(f"Renamed columns: {df.columns.tolist()}")
        
        # Ensure required columns exist
        required_columns = ['OrderID', 'Date', 'Customer_ID', 'Product_Category', 
                           'Total Sales', 'State']
        
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            print(f"Warning: Missing columns: {missing_columns}")
            print(f"Available columns: {df.columns.tolist()}")
            # Create dummy columns if missing
            for col in missing_columns:
                if col == 'OrderID':
                    df['OrderID'] = [f'ORD{i:06d}' for i in range(1, len(df) + 1)]
                elif col == 'Date':
                    df['Date'] = pd.date_range('2025-01-01', periods=len(df), freq='D')
                elif col == 'Customer_ID':
                    df['Customer_ID'] = [f'CUST{i:05d}' for i in range(1, len(df) + 1)]
                elif col == 'Product_Category':
                    df['Product_Category'] = 'General'
                elif col == 'Total Sales':
                    df['Total Sales'] = df['Quantity'] * df['Unit Price'] if 'Quantity' in df.columns and 'Unit Price' in df.columns else 100
                elif col == 'State':
                    df['State'] = 'Unknown'
        
        # Handle missing values
        if 'Review Text' not in df.columns:
            df['Review Text'] = 'No review'
        else:
            df['Review Text'] = df['Review Text'].fillna('No review')
        
        if 'Review Rating' in df.columns:
            df['Review Rating'] = df['Review Rating'].fillna(df['Review Rating'].median())
        else:
            df['Review Rating'] = 4.0
        
        if 'Quantity' not in df.columns:
            df['Quantity'] = 1
        
        if 'Unit Price' not in df.columns:
            df['Unit Price'] = df['Total Sales'] / df['Quantity'] if 'Total Sales' in df.columns else 100
        
        if 'Payment Method' not in df.columns:
            df['Payment Method'] = 'Unknown'
        
        if 'Delivery Status' not in df.columns:
            df['Delivery Status'] = 'Delivered'
        
        if 'Country' not in df.columns:
            df['Country'] = 'India'
        
        # Remove duplicates
        if 'OrderID' in df.columns:
            df = df.drop_duplicates(subset=['OrderID'])
        
        # Convert date
        if 'Date' in df.columns:
            try:
                df['Date'] = pd.to_datetime(df['Date'])
            except:
                print("Warning: Could not convert Date column, creating dummy dates")
                df['Date'] = pd.date_range('2025-01-01', periods=len(df), freq='D')
        
        # Data validation - remove negative quantities and prices
        if 'Quantity' in df.columns:
            df = df[df['Quantity'] > 0]
        if 'Unit Price' in df.columns:
            df = df[df['Unit Price'] > 0]
        if 'Total Sales' in df.columns:
            df = df[df['Total Sales'] > 0]
        
        # Outlier detection using IQR (optional)
        for col in ['Quantity', 'Unit Price', 'Total Sales']:
            if col in df.columns:
                try:
                    Q1 = df[col].quantile(0.25)
                    Q3 = df[col].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    df = df[(df[col] >= lower_bound) & (df[col] <= upper_bound)]
                except:
                    pass
        
        self.df = df
        print(f"Data cleaned: {len(df)} records remaining")
        return df
    
    def feature_engineering(self):
        """Create additional features for analysis"""
        if self.df is None:
            return None
            
        df = self.df.copy()
        
        # Time-based features
        if 'Date' in df.columns:
            df['Month'] = df['Date'].dt.month
            df['Quarter'] = df['Date'].dt.quarter
            df['Year'] = df['Date'].dt.year
            df['DayOfWeek'] = df['Date'].dt.dayofweek
            df['MonthName'] = df['Date'].dt.month_name()
        
        # Customer metrics
        if 'Customer_ID' in df.columns and 'Total Sales' in df.columns:
            customer_metrics = df.groupby('Customer_ID').agg({
                'Total Sales': 'sum',
                'OrderID': 'count'
            }).rename(columns={'Total Sales': 'Total_Spend', 'OrderID': 'Order_Count'})
            
            df = df.merge(customer_metrics, on='Customer_ID', how='left')
            df['Avg_Order_Value'] = df['Total_Spend'] / df['Order_Count']
            df['Is_Repeat'] = df['Order_Count'] > 1
        
        # Category metrics
        if 'Product_Category' in df.columns and 'Total Sales' in df.columns:
            category_metrics = df.groupby('Product_Category').agg({
                'Total Sales': 'sum',
                'Quantity': 'sum'
            }).rename(columns={'Total Sales': 'Category_Revenue', 'Quantity': 'Category_Quantity'})
            
            df = df.merge(category_metrics, on='Product_Category', how='left')
            df['Category_Revenue_Pct'] = df['Category_Revenue'] / df['Total Sales'].sum() * 100
        
        # Delivery success rate
        if 'Delivery Status' in df.columns:
            df['Delivery_Success'] = df['Delivery Status'].apply(
                lambda x: 1 if str(x).lower() in ['delivered', 'completed', 'success'] else 0
            )
        
        # Rating categories
        if 'Review Rating' in df.columns:
            df['Rating_Category'] = pd.cut(
                df['Review Rating'], 
                bins=[0, 2, 3.5, 5], 
                labels=['Low', 'Medium', 'High']
            )
        
        self.processed_data = df
        return df
    
    def get_aggregated_metrics(self):
        """Calculate key business metrics"""
        if self.processed_data is None:
            return None
            
        df = self.processed_data
        
        metrics = {
            'total_revenue': df['Total Sales'].sum() if 'Total Sales' in df.columns else 0,
            'total_orders': len(df['OrderID'].unique()) if 'OrderID' in df.columns else 0,
            'avg_order_value': df['Total Sales'].mean() if 'Total Sales' in df.columns else 0,
            'unique_customers': len(df['Customer_ID'].unique()) if 'Customer_ID' in df.columns else 0,
            'avg_rating': df['Review Rating'].mean() if 'Review Rating' in df.columns else 0,
            'delivery_success_rate': df['Delivery_Success'].mean() * 100 if 'Delivery_Success' in df.columns else 0,
            'top_state': df.groupby('State')['Total Sales'].sum().idxmax() if 'State' in df.columns and 'Total Sales' in df.columns else 'Unknown',
            'top_category': df.groupby('Product_Category')['Total Sales'].sum().idxmax() if 'Product_Category' in df.columns and 'Total Sales' in df.columns else 'Unknown',
            'repeat_customer_rate': df['Is_Repeat'].mean() * 100 if 'Is_Repeat' in df.columns else 0
        }
        
        return metrics
    
    def prepare_time_series_data(self):
        """Prepare data for time series forecasting"""
        if self.processed_data is None:
            return None
            
        df = self.processed_data
        
        # Daily sales aggregation
        if 'Date' in df.columns and 'Total Sales' in df.columns:
            daily_sales = df.groupby('Date')['Total Sales'].sum().reset_index()
            daily_sales.columns = ['ds', 'y']
            
            # Monthly sales aggregation
            df['YearMonth'] = df['Date'].dt.to_period('M')
            monthly_sales = df.groupby('YearMonth')['Total Sales'].sum().reset_index()
            monthly_sales['ds'] = monthly_sales['YearMonth'].dt.start_time
            monthly_sales['y'] = monthly_sales['Total Sales']
            
            return {
                'daily': daily_sales,
                'monthly': monthly_sales[['ds', 'y']]
            }
        else:
            print("Warning: Date or Total Sales columns missing for time series")
            return None
    
    def get_state_category_aggregates(self):
        """Get state and category level aggregates"""
        if self.processed_data is None:
            return None
            
        df = self.processed_data
        
        result = {}
        
        # State-wise aggregates
        if 'State' in df.columns:
            state_agg = df.groupby('State').agg({
                'Total Sales': 'sum',
                'Quantity': 'sum',
                'OrderID': 'count',
                'Review Rating': 'mean',
                'Delivery_Success': 'mean'
            }).reset_index()
            
            state_agg['Delivery_Success_Rate'] = state_agg['Delivery_Success'] * 100
            result['state'] = state_agg
        
        # Category-wise aggregates
        if 'Product_Category' in df.columns:
            category_agg = df.groupby('Product_Category').agg({
                'Total Sales': 'sum',
                'Quantity': 'sum',
                'OrderID': 'count',
                'Review Rating': 'mean'
            }).reset_index()
            result['category'] = category_agg
        
        return result if result else None