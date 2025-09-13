"""
Basic tests for IDEAM Rainfall Data Fetcher

These tests verify the basic functionality of the IDEAMRainfallFetcher class.
"""

import unittest
import sys
import os
import pandas as pd
from datetime import datetime, timedelta

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from ideam_rainfall import IDEAMRainfallFetcher


class TestIDEAMRainfallFetcher(unittest.TestCase):
    """Test cases for IDEAMRainfallFetcher class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.fetcher = IDEAMRainfallFetcher()
        
    def test_initialization(self):
        """Test fetcher initialization."""
        self.assertIsNotNone(self.fetcher.base_url)
        self.assertIsNotNone(self.fetcher.headers)
        self.assertEqual(self.fetcher.base_url, "https://www.datos.gov.co/resource/s54a-sgyg.json")
        self.assertEqual(self.fetcher.headers["User-Agent"], "Python-IDEAM-Client")
    
    def test_create_aggregations_empty_data(self):
        """Test aggregation with empty data."""
        empty_df = pd.DataFrame()
        raw_df, agg_30min_df, agg_daily_df = self.fetcher.create_aggregations(empty_df)
        
        self.assertIsNone(raw_df)
        self.assertIsNone(agg_30min_df)
        self.assertIsNone(agg_daily_df)
    
    def test_create_aggregations_none_data(self):
        """Test aggregation with None data."""
        raw_df, agg_30min_df, agg_daily_df = self.fetcher.create_aggregations(None)
        
        self.assertIsNone(raw_df)
        self.assertIsNone(agg_30min_df)
        self.assertIsNone(agg_daily_df)
    
    def test_save_all_files_empty_data(self):
        """Test saving files with empty data."""
        empty_df = pd.DataFrame()
        saved_files = self.fetcher.save_all_files(empty_df, empty_df, empty_df)
        
        self.assertEqual(len(saved_files), 0)
    
    def test_show_summary_stats_empty_data(self):
        """Test summary stats with empty data."""
        # This should not raise an exception
        self.fetcher.show_summary_stats(None, None, None)
        self.fetcher.show_summary_stats(pd.DataFrame(), pd.DataFrame(), pd.DataFrame())


if __name__ == '__main__':
    unittest.main()


