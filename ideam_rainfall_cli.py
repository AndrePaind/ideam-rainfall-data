#!/usr/bin/env python3
"""
Command-line interface for IDEAM Rainfall Data Fetcher

Usage:
    python ideam_rainfall_cli.py [--days DAYS] [--output OUTPUT_DIR]
"""

import argparse
import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from ideam_rainfall import IDEAMRainfallFetcher


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(
        description="Fetch and process rainfall data from Colombia's IDEAM",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python ideam_rainfall_cli.py
  python ideam_rainfall_cli.py --days 14
  python ideam_rainfall_cli.py --days 7 --output ./my_data
        """
    )
    
    parser.add_argument(
        '--days', 
        type=int, 
        default=7,
        help='Number of days to look back from today (default: 7)'
    )
    
    parser.add_argument(
        '--output', 
        type=str, 
        default=None,
        help='Output directory for CSV files (default: current directory)'
    )
    
    parser.add_argument(
        '--version', 
        action='version', 
        version='IDEAM Rainfall Data Fetcher 1.0.0'
    )
    
    args = parser.parse_args()
    
    # Create fetcher and run analysis
    fetcher = IDEAMRainfallFetcher()
    
    try:
        result = fetcher.run_full_analysis(
            days_back=args.days,
            output_dir=args.output
        )
        
        if result[0] is not None:
            print("\n✅ Analysis completed successfully!")
            sys.exit(0)
        else:
            print("\n❌ No data found. Try increasing the --days parameter.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️ Operation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()


