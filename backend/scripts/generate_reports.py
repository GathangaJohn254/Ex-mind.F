"""
Generate Reports Script - Create various system reports
"""
import sys
import os
import json
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.services.reporting_service import ReportingService
from app.utils.logger import get_logger

logger = get_logger(__name__)

def generate_donation_report(days=30):
    """Generate donation report"""
    app = create_app('prod')
    with app.app_context():
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        service = ReportingService()
        report = service.generate_donation_report(start_date, end_date)
        
        # Save report
        report_dir = "reports"
        os.makedirs(report_dir, exist_ok=True)
        
        report_file = os.path.join(report_dir, f"donation_report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json")
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"Donation report saved to: {report_file}")
        print(f"Total donations: {report['summary']['total_donations']}")
        print(f"Total amount: KES {report['summary']['total_amount']:,.2f}")
        
        return report

def generate_crisis_report(days=30):
    """Generate crisis report"""
    app = create_app('prod')
    with app.app_context():
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        service = ReportingService()
        report = service.generate_crisis_report(start_date, end_date)
        
        # Save report
        report_dir = "reports"
        os.makedirs(report_dir, exist_ok=True)
        
        report_file = os.path.join(report_dir, f"crisis_report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json")
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"Crisis report saved to: {report_file}")
        print(f"Total crises: {report['summary']['total_crises']}")
        print(f"Escalation rate: {report['summary']['escalation_rate']:.1f}%")
        
        return report

def generate_user_activity_report(days=30):
    """Generate user activity report"""
    app = create_app('prod')
    with app.app_context():
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        service = ReportingService()
        report = service.generate_user_activity_report(start_date, end_date)
        
        # Save report
        report_dir = "reports"
        os.makedirs(report_dir, exist_ok=True)
        
        report_file = os.path.join(report_dir, f"user_activity_report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json")
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"User activity report saved to: {report_file}")
        print(f"New users: {report['summary']['new_users']}")
        print(f"Active users: {report['summary']['active_users']}")
        
        return report

def generate_system_health_report():
    """Generate system health report"""
    app = create_app('prod')
    with app.app_context():
        service = ReportingService()
        report = service.generate_system_health_report()
        
        # Save report
        report_dir = "reports"
        os.makedirs(report_dir, exist_ok=True)
        
        report_file = os.path.join(report_dir, f"system_health_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json")
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"System health report saved to: {report_file}")
        print(f"System status: {report['system_health']['status']}")
        print(f"Database: {report['system_health']['database']}")
        print(f"Redis: {report['system_health']['redis']}")
        
        return report

def generate_all_reports():
    """Generate all reports"""
    print("Generating all reports...\n")
    
    donation = generate_donation_report()
    crisis = generate_crisis_report()
    user_activity = generate_user_activity_report()
    system_health = generate_system_health_report()
    
    print("\n" + "="*50)
    print("All reports generated successfully!")
    
    return {
        'donation': donation,
        'crisis': crisis,
        'user_activity': user_activity,
        'system_health': system_health
    }

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Generate reports')
    parser.add_argument('--type', choices=['donation', 'crisis', 'user', 'health', 'all'], default='all')
    parser.add_argument('--days', type=int, default=30, help='Days for report period')
    
    args = parser.parse_args()
    
    if args.type == 'donation':
        generate_donation_report(args.days)
    elif args.type == 'crisis':
        generate_crisis_report(args.days)
    elif args.type == 'user':
        generate_user_activity_report(args.days)
    elif args.type == 'health':
        generate_system_health_report()
    else:
        generate_all_reports()