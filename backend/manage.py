#!/usr/bin/env python
"""
Management script for Ex-Mind application
"""
import click
from flask.cli import FlaskGroup
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.volunteer import Volunteer
from scripts.seed_db import seed_all

@click.group(cls=FlaskGroup, create_app=lambda: create_app('dev'))
def cli():
    """Management script for Ex-Mind"""
    pass

@cli.command('db-init')
def db_init():
    """Initialize database"""
    db.create_all()
    click.echo('Database initialized')

@cli.command('db-drop')
def db_drop():
    """Drop all tables"""
    if click.confirm('Are you sure you want to drop all tables?'):
        db.drop_all()
        click.echo('Database dropped')

@cli.command('db-seed')
def db_seed():
    """Seed database with test data"""
    seed_all()
    click.echo('Database seeded')

@cli.command('create-admin')
@click.option('--email', prompt=True)
@click.option('--password', prompt=True, hide_input=True, confirmation_prompt=True)
def create_admin(email, password):
    """Create admin user"""
    user = User(
        email=email,
        first_name='Admin',
        last_name='User',
        is_admin=True,
        is_verified=True
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    click.echo(f'Admin user created: {email}')

@cli.command('create-volunteer')
@click.option('--email', prompt=True)
@click.option('--password', prompt=True, hide_input=True, confirmation_prompt=True)
@click.option('--first-name', prompt=True)
@click.option('--last-name', prompt=True)
def create_volunteer(email, password, first_name, last_name):
    """Create volunteer user"""
    user = User(
        email=email,
        first_name=first_name,
        last_name=last_name,
        is_volunteer=True,
        is_verified=True
    )
    user.set_password(password)
    db.session.add(user)
    db.session.flush()
    
    volunteer = Volunteer(
        user_id=user.user_id,
        first_name=first_name,
        last_name=last_name,
        email=email,
        availability={},
        expertise=[]
    )
    db.session.add(volunteer)
    db.session.commit()
    click.echo(f'Volunteer created: {email}')

@cli.command('test-mpesa')
@click.option('--amount', default=10)
@click.option('--phone', default='254708374149')
def test_mpesa(amount, phone):
    """Test M-Pesa payment flow"""
    from app.services.mpesa_service import MpesaService
    service = MpesaService()
    result = service.simulate_payment(amount, phone, user_id=1)
    click.echo(f'M-Pesa test result: {result}')

@cli.command('show-stats')
def show_stats():
    """Show database statistics"""
    users = User.query.count()
    volunteers = Volunteer.query.count()
    donations = db.session.query(db.func.sum(Donation.amount)).filter(
        Donation.payment_status == 'completed'
    ).scalar() or 0
    
    click.echo(f"""
    Database Statistics:
    ===================
    Users: {users}
    Volunteers: {volunteers}
    Total Donations: KES {donations:,.2f}
    """)

if __name__ == '__main__':
    cli()