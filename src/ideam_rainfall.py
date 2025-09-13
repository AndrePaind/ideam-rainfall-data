"""
IDEAM Rainfall Data Fetcher and Aggregator

This module provides functionality to fetch rainfall data from Colombia's IDEAM
(Institute of Hydrology, Meteorology and Environmental Studies) and create
various aggregations (raw, 30-minute, daily).

Author: Your Name
License: MIT
"""

import requests
import pandas as pd
from datetime import datetime, timedelta
import time
import os
import numpy as np
from typing import Tuple, Optional, List


class IDEAMRainfallFetcher:
    """
    A class to fetch and process rainfall data from IDEAM's public API.
    """
    
    def __init__(self, base_url: str = "https://www.datos.gov.co/resource/s54a-sgyg.json"):
        """
        Initialize the IDEAM Rainfall Fetcher.
        
        Args:
            base_url (str): The base URL for the IDEAM API
        """
        self.base_url = base_url
        self.headers = {"User-Agent": "Python-IDEAM-Client"}
    
    def get_rainfall_data_with_rain_only(self, days_back: int = 7) -> Optional[pd.DataFrame]:
        """
        Get rainfall data but ONLY records where it's actually raining.
        
        Args:
            days_back (int): Number of days to look back from today
            
        Returns:
            pd.DataFrame: DataFrame containing rainfall data, or None if no data found
        """
        print("🌧️ IDEAM RAINFALL DATA - ONLY ACTUAL RAIN EVENTS")
        print("🎯 Filtering: valorobservado > 0 (only when it's raining)")
        print("📊 Aggregations: Raw + 30min + Daily")
        print("=" * 60)

        # Calculate date range
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days_back)

        print(f"📅 Date range: {start_date} to {end_date} ({days_back} días hacia atrás)")
        print(f"🔍 Sensor: PRECIPITACIÓN (with accent)")
        print(f"💧 Filter: Only records with actual rainfall > 0mm")

        # Try different approaches to get rainfall data
        approaches = [
            {
                "name": "Medium sample with rain filter",
                "params": {
                    "$limit": 10000,
                    "$order": "fechaobservacion DESC",
                    "$where": f"descripcionsensor = 'PRECIPITACIÓN' AND valorobservado > 0"
                }
            },
            {
                "name": "Large sample with rain filter",
                "params": {
                    "$limit": 50000,
                    "$order": "fechaobservacion DESC",
                    "$where": f"descripcionsensor = 'PRECIPITACIÓN' AND valorobservado > 0"
                }
            },
            {
                "name": "Date range with rain filter",
                "params": {
                    "$limit": 50000,
                    "$order": "fechaobservacion DESC",
                    "$where": f"descripcionsensor = 'PRECIPITACIÓN' AND valorobservado > 0 AND fechaobservacion >= '{start_date}T00:00:00.000'"
                }
            },
            {
                "name": "All precipitation data (filter rain client-side)",
                "params": {
                    "$limit": 20000,
                    "$order": "fechaobservacion DESC",
                    "$where": "descripcionsensor = 'PRECIPITACIÓN'"
                }
            }
        ]

        for i, approach in enumerate(approaches, 1):
            print(f"\n🔄 Approach {i}: {approach['name']}")
            print(f"   📊 Limit: {approach['params']['$limit']}")
            print(f"   🔍 WHERE: {approach['params']['$where']}")

            try:
                response = requests.get(self.base_url, headers=self.headers, 
                                     params=approach['params'], timeout=60)
                print(f"   📊 Status: {response.status_code}")

                if response.status_code == 200:
                    data = response.json()
                    if data:
                        df = pd.DataFrame(data)
                        print(f"   ✅ Got {len(df)} total records")

                        # Client-side filtering for rain if needed
                        if "filter rain client-side" in approach['name']:
                            df['valor_numeric'] = pd.to_numeric(df['valorobservado'], errors='coerce')
                            df = df[df['valor_numeric'] > 0]
                            print(f"   🌧️ Filtered to {len(df)} records with actual rain")
                        else:
                            df['valor_numeric'] = pd.to_numeric(df['valorobservado'], errors='coerce')
                            df = df.dropna(subset=['valor_numeric'])
                            print(f"   🌧️ Records with rain: {len(df)}")

                        if not df.empty:
                            # Process datetime
                            df['fecha_dt'] = pd.to_datetime(df['fechaobservacion'], errors='coerce')
                            df = df.dropna(subset=['fecha_dt'])

                            if not df.empty:
                                date_range = f"{df['fecha_dt'].dt.date.min()} to {df['fecha_dt'].dt.date.max()}"
                                stations = df['codigoestacion'].nunique()
                                total_rain = df['valor_numeric'].sum()

                                print(f"   📅 Date range: {date_range}")
                                print(f"   🏭 Stations with rain: {stations}")
                                print(f"   🌧️ Total rainfall: {total_rain:.1f} mm")
                                print(f"   📈 Average per record: {df['valor_numeric'].mean():.2f} mm")
                                print(f"   🌊 Max intensity: {df['valor_numeric'].max():.1f} mm")

                                print(f"   🎉 SUCCESS! Using this data for aggregations")
                                return df
                            else:
                                print(f"   ❌ No valid dates after processing")
                        else:
                            print(f"   ❌ No rain data found")
                    else:
                        print(f"   ❌ Empty response")
                else:
                    print(f"   ❌ Failed: {response.status_code}")

            except Exception as e:
                print(f"   ❌ Error: {e}")

            time.sleep(2)

        print(f"\n❌ Could not get rainfall data")
        return None

    def create_aggregations(self, df: pd.DataFrame) -> Tuple[Optional[pd.DataFrame], 
                                                           Optional[pd.DataFrame], 
                                                           Optional[pd.DataFrame]]:
        """
        Create 30-minute and daily aggregations from raw rainfall data.
        
        Args:
            df (pd.DataFrame): Raw rainfall data
            
        Returns:
            Tuple of (raw_df, agg_30min_df, agg_daily_df)
        """
        print(f"\n📊 CREATING AGGREGATIONS")
        print("=" * 30)

        if df is None or df.empty:
            print("❌ No data to aggregate")
            return None, None, None

        print(f"📈 Processing {len(df)} rain records...")

        # Ensure we have the right columns
        df = df.copy()
        df['fecha_dt'] = pd.to_datetime(df['fechaobservacion'])
        df['valor_numeric'] = pd.to_numeric(df['valorobservado'], errors='coerce')
        df = df.dropna(subset=['fecha_dt', 'valor_numeric'])

        # Set datetime as index for resampling
        df = df.set_index('fecha_dt').sort_index()

        print(f"✅ Data prepared for aggregation")
        print(f"   📅 Time range: {df.index.min()} to {df.index.max()}")
        print(f"   🏭 Stations: {df['codigoestacion'].nunique()}")

        # 1. RAW DATA (only with rain)
        raw_df = df.reset_index()
        print(f"📄 Raw data: {len(raw_df)} records with actual rainfall")

        # 2. 30-MINUTE AGGREGATION
        print(f"⏰ Creating 30-minute aggregations...")
        agg_30min_list = []

        for station in df['codigoestacion'].unique():
            station_data = df[df['codigoestacion'] == station].copy()

            # Resample to 30-minute intervals, summing rainfall
            resampled = station_data.resample('30min').agg({
                'valor_numeric': 'sum',
                'nombreestacion': 'first',
                'departamento': 'first',
                'municipio': 'first',
                'latitud': 'first',
                'longitud': 'first',
                'unidadmedida': 'first'
            })

            # Only keep intervals with rain
            resampled = resampled[resampled['valor_numeric'] > 0]

            if not resampled.empty:
                resampled['codigoestacion'] = station
                resampled['intervalo_30min'] = resampled.index
                agg_30min_list.append(resampled.reset_index())

        if agg_30min_list:
            agg_30min_df = pd.concat(agg_30min_list, ignore_index=True)
            agg_30min_df = agg_30min_df.rename(columns={'valor_numeric': 'lluvia_30min_mm'})
            print(f"✅ 30-minute aggregation: {len(agg_30min_df)} intervals with rain")
        else:
            agg_30min_df = pd.DataFrame()
            print(f"❌ No 30-minute intervals created")

        # 3. DAILY AGGREGATION
        print(f"📅 Creating daily aggregations...")
        agg_daily_list = []

        for station in df['codigoestacion'].unique():
            station_data = df[df['codigoestacion'] == station].copy()

            # Resample to daily intervals
            resampled = station_data.resample('D').agg({
                'valor_numeric': 'sum',
                'nombreestacion': 'first',
                'departamento': 'first',
                'municipio': 'first',
                'latitud': 'first',
                'longitud': 'first',
                'unidadmedida': 'first'
            })

            # Only keep days with rain
            resampled = resampled[resampled['valor_numeric'] > 0]

            if not resampled.empty:
                resampled['codigoestacion'] = station
                resampled['fecha'] = resampled.index.date
                agg_daily_list.append(resampled.reset_index(drop=True))

        if agg_daily_list:
            agg_daily_df = pd.concat(agg_daily_list, ignore_index=True)
            agg_daily_df = agg_daily_df.rename(columns={'valor_numeric': 'lluvia_diaria_mm'})
            print(f"✅ Daily aggregation: {len(agg_daily_df)} station-days with rain")
        else:
            agg_daily_df = pd.DataFrame()
            print(f"❌ No daily aggregations created")

        return raw_df, agg_30min_df, agg_daily_df

    def save_all_files(self, raw_df: pd.DataFrame, agg_30min_df: pd.DataFrame, 
                      agg_daily_df: pd.DataFrame, output_dir: str = None) -> List[str]:
        """
        Save all three datasets to local files.
        
        Args:
            raw_df: Raw rainfall data
            agg_30min_df: 30-minute aggregated data
            agg_daily_df: Daily aggregated data
            output_dir: Directory to save files (defaults to current directory)
            
        Returns:
            List of saved file paths
        """
        print(f"\n💾 SAVING ALL FILES")
        print("=" * 25)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M')
        saved_files = []
        
        if output_dir is None:
            output_dir = os.getcwd()
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        # 1. Raw data with rain
        if raw_df is not None and not raw_df.empty:
            filename_raw = f"ideam_lluvia_raw_{timestamp}.csv"
            filepath_raw = os.path.join(output_dir, filename_raw)
            raw_df.to_csv(filepath_raw, index=False)

            print(f"📄 Raw data: {filepath_raw}")
            print(f"   📊 Records: {len(raw_df):,}")
            print(f"   🌧️ Total rainfall: {raw_df['valor_numeric'].sum():.1f} mm")

            saved_files.append(filepath_raw)

        # 2. 30-minute aggregations
        if agg_30min_df is not None and not agg_30min_df.empty:
            filename_30min = f"ideam_lluvia_30min_{timestamp}.csv"
            filepath_30min = os.path.join(output_dir, filename_30min)
            agg_30min_df.to_csv(filepath_30min, index=False)

            print(f"⏰ 30-min aggregated: {filepath_30min}")
            print(f"   📊 Intervals: {len(agg_30min_df):,}")
            print(f"   🌧️ Total rainfall: {agg_30min_df['lluvia_30min_mm'].sum():.1f} mm")

            saved_files.append(filepath_30min)

        # 3. Daily aggregations
        if agg_daily_df is not None and not agg_daily_df.empty:
            filename_daily = f"ideam_lluvia_diaria_{timestamp}.csv"
            filepath_daily = os.path.join(output_dir, filename_daily)
            agg_daily_df.to_csv(filepath_daily, index=False)

            print(f"📅 Daily aggregated: {filepath_daily}")
            print(f"   📊 Station-days: {len(agg_daily_df):,}")
            print(f"   🌧️ Total rainfall: {agg_daily_df['lluvia_diaria_mm'].sum():.1f} mm")

            saved_files.append(filepath_daily)

        print(f"\n✅ Files saved to: {output_dir}")
        print(f"📁 Generated {len(saved_files)} files:")
        for f in saved_files:
            file_size = os.path.getsize(f) / 1024  # KB
            print(f"   • {os.path.basename(f)} ({file_size:.1f} KB)")

        return saved_files

    def show_summary_stats(self, raw_df: pd.DataFrame, agg_30min_df: pd.DataFrame, 
                          agg_daily_df: pd.DataFrame) -> None:
        """
        Show summary statistics for all datasets.
        
        Args:
            raw_df: Raw rainfall data
            agg_30min_df: 30-minute aggregated data
            agg_daily_df: Daily aggregated data
        """
        print(f"\n📊 FINAL SUMMARY STATISTICS")
        print("=" * 40)

        if raw_df is not None and not raw_df.empty:
            print(f"📄 RAW DATA (minute-by-minute):")
            print(f"   📊 Total records: {len(raw_df):,}")
            print(f"   🏭 Stations: {raw_df['codigoestacion'].nunique()}")
            print(f"   🌧️ Total rainfall: {raw_df['valor_numeric'].sum():.1f} mm")
            print(f"   📈 Average per record: {raw_df['valor_numeric'].mean():.2f} mm")
            print(f"   🌊 Max intensity: {raw_df['valor_numeric'].max():.1f} mm")

            # Top 5 rainiest stations
            top_stations = raw_df.groupby(['codigoestacion', 'nombreestacion'])['valor_numeric'].sum().sort_values(ascending=False).head(5)
            print(f"   🏆 Top 5 rainiest stations:")
            for (codigo, nombre), total in top_stations.items():
                print(f"      {nombre} ({codigo}): {total:.1f} mm")

        if agg_30min_df is not None and not agg_30min_df.empty:
            print(f"\n⏰ 30-MINUTE AGGREGATED:")
            print(f"   📊 Total intervals: {len(agg_30min_df):,}")
            print(f"   🏭 Stations: {agg_30min_df['codigoestacion'].nunique()}")
            print(f"   🌧️ Total rainfall: {agg_30min_df['lluvia_30min_mm'].sum():.1f} mm")
            print(f"   📈 Average per interval: {agg_30min_df['lluvia_30min_mm'].mean():.2f} mm")

        if agg_daily_df is not None and not agg_daily_df.empty:
            print(f"\n📅 DAILY AGGREGATED:")
            print(f"   📊 Total station-days: {len(agg_daily_df):,}")
            print(f"   🏭 Stations: {agg_daily_df['codigoestacion'].nunique()}")
            print(f"   🌧️ Total rainfall: {agg_daily_df['lluvia_diaria_mm'].sum():.1f} mm")
            print(f"   📈 Average per day: {agg_daily_df['lluvia_diaria_mm'].mean():.2f} mm")

            # Rainiest days
            if 'fecha' in agg_daily_df.columns:
                rainiest_days = agg_daily_df.groupby('fecha')['lluvia_diaria_mm'].sum().sort_values(ascending=False).head(3)
                print(f"   🌊 Rainiest days:")
                for fecha, total in rainiest_days.items():
                    print(f"      {fecha}: {total:.1f} mm")

    def run_full_analysis(self, days_back: int = 7, output_dir: str = None) -> Tuple[Optional[pd.DataFrame], 
                                                                                    Optional[pd.DataFrame], 
                                                                                    Optional[pd.DataFrame]]:
        """
        Run the complete rainfall analysis pipeline.
        
        Args:
            days_back (int): Number of days to look back from today
            output_dir (str): Directory to save output files
            
        Returns:
            Tuple of (raw_df, agg_30min_df, agg_daily_df)
        """
        print("🌧️ IDEAM RAINFALL DATA - SMART AGGREGATIONS")
        print("🎯 Only downloads data when it's actually raining")
        print("📊 Provides: Raw + 30min + Daily aggregations")
        print("=" * 60)

        # Step 1: Get rainfall data (only when raining)
        raw_rainfall_df = self.get_rainfall_data_with_rain_only(days_back)

        if raw_rainfall_df is None or raw_rainfall_df.empty:
            print("❌ No rainfall data found")
            return None, None, None

        # Step 2: Create aggregations
        raw_df, agg_30min_df, agg_daily_df = self.create_aggregations(raw_rainfall_df)

        # Step 3: Save all files
        saved_files = self.save_all_files(raw_df, agg_30min_df, agg_daily_df, output_dir)

        # Step 4: Show summary
        self.show_summary_stats(raw_df, agg_30min_df, agg_daily_df)

        print(f"\n🎉 COMPLETE SUCCESS!")
        print(f"📁 Generated {len(saved_files)} files")

        return raw_df, agg_30min_df, agg_daily_df


def main():
    """Main execution function for command-line usage."""
    fetcher = IDEAMRainfallFetcher()
    result = fetcher.run_full_analysis()


if __name__ == "__main__":
    main()


