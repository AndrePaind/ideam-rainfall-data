#!/usr/bin/env python3
"""
Basic usage example for IDEAM Rainfall Data Fetcher

This script demonstrates how to use the IDEAMRainfallFetcher class
to get rainfall data and create aggregations.
"""

import sys
import os

# Add the src directory to the path so we can import our module
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from ideam_rainfall import IDEAMRainfallFetcher


def main():
    """Run basic usage example."""
    print("🌧️ IDEAM Rainfall Data - Basic Usage Example")
    print("=" * 50)
    
    # Create fetcher instance
    fetcher = IDEAMRainfallFetcher()
    
    # Example 1: Get rainfall data for last 3 days
    print("\n📊 Example 1: Getting rainfall data for last 3 days")
    print("-" * 50)
    
    raw_df = fetcher.get_rainfall_data_with_rain_only(days_back=3)
    
    if raw_df is not None and not raw_df.empty:
        print(f"✅ Successfully retrieved {len(raw_df)} rainfall records")
        print(f"📅 Date range: {raw_df['fecha_dt'].dt.date.min()} to {raw_df['fecha_dt'].dt.date.max()}")
        print(f"🏭 Stations: {raw_df['codigoestacion'].nunique()}")
        print(f"🌧️ Total rainfall: {raw_df['valor_numeric'].sum():.1f} mm")
        
        # Example 2: Create aggregations
        print("\n📊 Example 2: Creating aggregations")
        print("-" * 50)
        
        raw_df, agg_30min_df, agg_daily_df = fetcher.create_aggregations(raw_df)
        
        # Example 3: Save files
        print("\n💾 Example 3: Saving files")
        print("-" * 50)
        
        output_dir = "./example_output"
        saved_files = fetcher.save_all_files(raw_df, agg_30min_df, agg_daily_df, output_dir)
        
        print(f"\n🎉 Example completed successfully!")
        print(f"📁 Files saved to: {output_dir}")
        print(f"📊 Generated {len(saved_files)} files:")
        for file_path in saved_files:
            print(f"   • {os.path.basename(file_path)}")
            
    else:
        print("❌ No rainfall data found for the specified period")
        print("💡 Try increasing the days_back parameter or check your internet connection")


if __name__ == "__main__":
    main()


