import pytest
import pandas as pd
from pathlib import Path
import sys
import os

# إضافة المسار للوحدات
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_processor import DataProcessor

class TestDataProcessor:
    """اختبار معالج البيانات"""
    
    def setup_method(self):
        """إعداد قبل كل اختبار"""
        self.processor = DataProcessor("data/test_raw", "data/test_processed")
        self.test_file = self.processor.input_path / "test_data.csv"
        
        # إنشاء مجلدات الاختبار
        self.processor.setup_directories()
        
        # إنشاء بيانات اختبار
        test_df = pd.DataFrame({
            'id': [1, 2, 3],
            'value': [100, 200, 300],
            'category': ['A', 'B', 'A']
        })
        test_df.to_csv(self.test_file, index=False)
    
    def test_clean_data(self):
        """اختبار تنظيف البيانات"""
        df = pd.read_csv(self.test_file)
        cleaned_df = self.processor.clean_data(df)
        
        assert len(cleaned_df) == 3
        assert 'id' in cleaned_df.columns
    
    def test_enrich_data(self):
        """اختبار إثراء البيانات"""
        df = pd.read_csv(self.test_file)
        enriched_df = self.processor.enrich_data(df)
        
        assert len(enriched_df) == 3
    
    def test_file_processing(self):
        """اختبار معالجة الملف"""
        result = self.processor.process_single_file(self.test_file)
        assert result is not None
        assert len(result) == 3

# تشغيل الاختبار من Terminal:
# pytest tests/test_processor.py -v