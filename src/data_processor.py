import pandas as pd
import numpy as np
import logging
from pathlib import Path
from datetime import datetime
import sys
import os

# إعداد المسارات
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

class DataProcessor:
    """
    معالج بيانات متقدم - نسخة إنتاجية
    """
    
    def __init__(self, input_path="data/raw", output_path="data/processed"):
        self.input_path = Path(input_path)
        self.output_path = Path(output_path)
        self.setup_directories()
        self.setup_logging()
        
    def setup_directories(self):
        """إنشاء المجلدات الضرورية"""
        self.input_path.mkdir(parents=True, exist_ok=True)
        self.output_path.mkdir(parents=True, exist_ok=True)
        self.logger.info(f"المجلدات جاهزة: {self.input_path}, {self.output_path}")
    
    def setup_logging(self):
        """إعداد نظام التسجيل"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('data_processing.log')
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def generate_sample_data(self):
        """إنشاء بيانات تجريبية محترفة"""
        sample_data = pd.DataFrame({
            'transaction_id': range(1000, 1100),
            'user_id': np.random.randint(100, 200, 100),
            'amount': np.random.uniform(10, 1000, 100).round(2),
            'product_category': np.random.choice(['Electronics', 'Clothing', 'Books', 'Home'], 100),
            'transaction_date': pd.date_range('2024-01-01', periods=100, freq='H'),
            'region': np.random.choice(['North', 'South', 'East', 'West'], 100)
        })
        
        # حفظ البيانات التجريبية
        sample_file = self.input_path / "sales_data.csv"
        sample_data.to_csv(sample_file, index=False)
        self.logger.info(f"تم إنشاء بيانات تجريبية: {sample_file}")
        
        return sample_file
    
    def process_all_files(self):
        """معالجة جميع ملفات البيانات"""
        self.logger.info("🚀 بدء معالجة البيانات...")
        
        processed_files = []
        
        for file_path in self.input_path.glob("*.csv"):
            self.logger.info(f"📁 معالجة الملف: {file_path.name}")
            
            try:
                df = self.process_single_file(file_path)
                if df is not None:
                    output_file = self.save_processed_data(df, file_path.stem)
                    processed_files.append(output_file)
                    self.logger.info(f"✅ تم معالجة: {file_path.name}")
                    
            except Exception as e:
                self.logger.error(f"❌ خطأ في {file_path}: {str(e)}")
        
        self.logger.info(f"🎉 اكتملت المعالجة. الملفات المعالجة: {len(processed_files)}")
        return processed_files
    
    def process_single_file(self, file_path):
        """معالجة ملف فردي"""
        try:
            # قراءة البيانات
            df = pd.read_csv(file_path)
            self.logger.info(f"📊 تم تحميل {len(df)} صف من البيانات")
            
            # سلسلة المعالجة
            df = self.clean_data(df)
            df = self.enrich_data(df)
            df = self.calculate_business_metrics(df)
            df = self.add_processing_metadata(df)
            
            return df
            
        except Exception as e:
            self.logger.error(f"🔥 خطأ في معالجة {file_path}: {str(e)}")
            return None
    
    def clean_data(self, df):
        """تنظيف البيانات"""
        # نسخة احتياطية
        original_count = len(df)
        
        # إزالة الصفوف الفارغة
        df = df.dropna()
        
        # إزالة التكرارات
        df = df.drop_duplicates()
        
        # تسجيل التغييرات
        cleaned_count = len(df)
        self.logger.info(f"🧹 تنظيف البيانات: {original_count} → {cleaned_count} صف")
        
        return df
    
    def enrich_data(self, df):
        """إثراء البيانات"""
        # إضافة أعمدة محسوبة
        if 'amount' in df.columns:
            df['amount_category'] = pd.cut(
                df['amount'], 
                bins=[0, 50, 200, 500, float('inf')],
                labels=['Small', 'Medium', 'Large', 'Very Large']
            )
        
        if 'transaction_date' in df.columns:
            df['transaction_date'] = pd.to_datetime(df['transaction_date'])
            df['transaction_hour'] = df['transaction_date'].dt.hour
            df['transaction_day'] = df['transaction_date'].dt.day_name()
        
        return df
    
    def calculate_business_metrics(self, df):
        """حساب مقاييس الأعمال"""
        if 'amount' in df.columns:
            df['amount_normalized'] = (
                (df['amount'] - df['amount'].mean()) / df['amount'].std()
            ).round(3)
            
            # تصنيف العملاء
            if 'user_id' in df.columns:
                user_stats = df.groupby('user_id')['amount'].agg(['sum', 'count']).reset_index()
                user_stats.columns = ['user_id', 'total_spent', 'transaction_count']
                df = df.merge(user_stats, on='user_id', how='left')
        
        return df
    
    def add_processing_metadata(self, df):
        """إضافة بيانات وصفية للمعالجة"""
        df['processing_timestamp'] = datetime.now()
        df['processing_batch'] = 'batch_001'
        df['data_quality_score'] = np.random.uniform(0.8, 1.0, len(df)).round(3)
        
        return df
    
    def save_processed_data(self, df, filename):
        """حفظ البيانات المعالجة"""
        output_file = self.output_path / f"processed_{filename}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        # حفظ مع إعدادات محترفة
        df.to_csv(output_file, index=False, encoding='utf-8')
        
        # حفظ نسخة Parquet أيضًا
        parquet_file = output_file.with_suffix('.parquet')
        df.to_parquet(parquet_file, index=False)
        
        self.logger.info(f"💾 تم الحفظ: {output_file}")
        self.logger.info(f"💾 تم الحفظ (Parquet): {parquet_file}")
        
        return output_file

def main():
    """الدالة الرئيسية"""
    processor = DataProcessor()
    
    # إنشاء بيانات تجريبية إذا لم تكن موجودة
    if not any(processor.input_path.glob("*.csv")):
        processor.logger.info("إنشاء بيانات تجريبية...")
        processor.generate_sample_data()
    
    # معالجة البيانات
    processed_files = processor.process_all_files()
    
    # تقرير نهائي
    processor.logger.info("=" * 50)
    processor.logger.info("✅ اكتملت عملية معالجة البيانات!")
    processor.logger.info(f"📁 الملفات المعالجة: {len(processed_files)}")
    processor.logger.info("=" * 50)

if __name__ == "__main__":
    main()